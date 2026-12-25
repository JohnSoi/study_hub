"""
Вспомогательные функции модуля learning: вопросы тестов, сроки и файлы.
"""

import asyncio
from contextlib import suppress
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from fastapi import UploadFile

from app.core import (
    BYTES_IN_MEGABYTE,
    ConflictError,
    FileTooLargeError,
    NotFoundError,
    UnprocessableError,
    build_storage_key,
    ensure_upload_dir,
    resolve_storage_path,
    validate_file_upload,
)

from .consts import (
    QUESTION_MULTIPLE_CHOICE,
    QUESTION_SHORT_TEXT,
    QUESTION_SINGLE_CHOICE,
    QUIZ_OPTION_MIN_COUNT,
)
from .types import QuestionType


def normalize_learn_utc(value: datetime) -> datetime:
    """
    Приводит дату и время к UTC.

    Args:
        value: Дата и время с часовым поясом или без него.

    Returns:
        datetime: Осознанное время в UTC.

    Notes:
        Наивные значения трактуются как UTC.

    Examples:
        >>> normalize_learn_utc(datetime(2027, 1, 10, 18, 0)).isoformat()
        '2027-01-10T18:00:00+00:00'
    """

    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)

    return value.astimezone(UTC)


def validate_short_text_answer(correct_answer: Any) -> str:
    """
    Проверяет правильный ответ для вопроса `short_text`.

    Args:
        correct_answer: Правильный ответ.

    Returns:
        str: Очищенный непустой строковый ответ.

    Raises:
        UnprocessableError: Если ответ пустой.

    Notes:
        Варианты ответа для этого типа не используются.

    Examples:
        >>> validate_short_text_answer("Python")
        'Python'
    """
    text_answer: str = str(correct_answer).strip() if correct_answer is not None else ""

    if not text_answer:
        raise UnprocessableError("Правильный ответ не может быть пустым.", code="invalid_correct_answer")

    return text_answer


def validate_choice_options(options: list[str] | None) -> list[str]:
    """
    Проверяет список вариантов ответа тестового вопроса.

    Args:
        options: Варианты ответа или `None`.

    Returns:
        list[str]: Очищенные непустые уникальные варианты.

    Raises:
        UnprocessableError: Если вариантов меньше минимума или есть дубли.

    Notes:
        Пустые варианты отбрасываются перед проверкой.

    Examples:
        >>> validate_choice_options(["Да", "Нет"])
        ['Да', 'Нет']
    """
    raw_options: list[str] = [str(option).strip() for option in (options or [])]
    non_empty_options: list[str] = [option for option in raw_options if option]

    if len(non_empty_options) < QUIZ_OPTION_MIN_COUNT:
        raise UnprocessableError(
            f"Нужно минимум {QUIZ_OPTION_MIN_COUNT} варианта ответа.",
            code="invalid_question_options",
        )

    if len(set(non_empty_options)) != len(non_empty_options):
        raise UnprocessableError("Варианты ответа не должны повторяться.", code="invalid_question_options")

    return non_empty_options


def validate_single_choice_answer(options: list[str], correct_answer: Any) -> str:
    """
    Проверяет правильный ответ для вопроса `single_choice`.

    Args:
        options: Проверенные варианты ответа.
        correct_answer: Правильный ответ.

    Returns:
        str: Строковый ответ, входящий в варианты.

    Raises:
        UnprocessableError: Если ответ не строка или отсутствует в вариантах.

    Notes:
        Используется после `validate_choice_options`.

    Examples:
        >>> validate_single_choice_answer(["Да", "Нет"], "Да")
        'Да'
    """

    if isinstance(correct_answer, list):
        raise UnprocessableError(
            "Для single_choice правильный ответ должен быть строкой.",
            code="invalid_correct_answer",
        )

    single_answer: str = str(correct_answer).strip() if correct_answer is not None else ""

    if single_answer not in options:
        raise UnprocessableError(
            "Правильный ответ должен входить в варианты.",
            code="invalid_correct_answer",
        )

    return single_answer


def validate_multiple_choice_answer(options: list[str], correct_answer: Any) -> list[str]:
    """
    Проверяет правильный ответ для вопроса `multiple_choice`.

    Args:
        options: Проверенные варианты ответа.
        correct_answer: Правильный ответ (список строк).

    Returns:
        list[str]: Отсортированный список правильных ответов.

    Raises:
        UnprocessableError: Если ответ не список, пуст, содержит дубли или
            значения вне вариантов.

    Notes:
        Используется после `validate_choice_options`.

    Examples:
        >>> validate_multiple_choice_answer(["A", "B", "C"], ["A", "C"])
        ['A', 'C']
    """

    if not isinstance(correct_answer, list) or not correct_answer:
        raise UnprocessableError(
            "Для multiple_choice правильный ответ должен быть непустым списком.",
            code="invalid_correct_answer",
        )

    answers_list: list[str] = [str(option).strip() for option in correct_answer]

    if len(set(answers_list)) != len(answers_list):
        raise UnprocessableError("Правильные ответы не должны повторяться.", code="invalid_correct_answer")

    if any(answer not in options for answer in answers_list):
        raise UnprocessableError(
            "Все правильные ответы должны входить в варианты.",
            code="invalid_correct_answer",
        )

    return sorted(answers_list)


def validate_question_payload(
    question_type: QuestionType,
    options: list[str] | None,
    correct_answer: Any,
) -> tuple[list[str] | None, Any]:
    """
    Проверяет и нормализует параметры вопроса теста по его типу.

    Args:
        question_type: Тип вопроса (`single_choice`, `multiple_choice`, `short_text`).
        options: Варианты ответа для тестовых вопросов или `None`.
        correct_answer: Правильный ответ.

    Returns:
        tuple[list[str] | None, Any]: Очищенные варианты и правильный ответ.

    Raises:
        UnprocessableError: Если вариантов недостаточно, есть дубли или
            правильный ответ не согласован с вариантами/текстом.

    Notes:
        `single_choice` ожидает строку из `options`; `multiple_choice` —
        непустой список уникальных строк из `options`; `short_text` — непустую
        строку без вариантов.

    Examples:
        >>> options, answer = validate_question_payload(QuestionType.SHORT_TEXT, None, "Python")
    """

    if question_type == QuestionType.SHORT_TEXT:
        return None, validate_short_text_answer(correct_answer)

    if question_type == QuestionType.SINGLE_CHOICE:
        cleaned_options: list[str] = validate_choice_options(options)
        return cleaned_options, validate_single_choice_answer(cleaned_options, correct_answer)

    if question_type == QuestionType.MULTIPLE_CHOICE:
        cleaned_options = validate_choice_options(options)
        return cleaned_options, validate_multiple_choice_answer(cleaned_options, correct_answer)

    raise UnprocessableError("Неизвестный тип вопроса.", code="invalid_question_type")


def normalize_quiz_answer(value: Any) -> Any:
    """
    Нормализует ответ студента для сравнения с эталоном.

    Args:
        value: Строка, список строк или иное значение ответа.

    Returns:
        Any: Очищенная строка или отсортированный список строк.

    Notes:
        Для списков удаляются пустые значения и дубли; строки очищаются
        от крайних пробелов.

    Examples:
        >>> normalize_quiz_answer("  Python ")
        'Python'
    """

    if isinstance(value, list):
        items: list[str] = sorted({str(item).strip() for item in value if str(item).strip()})
        return items

    if value is None:
        return ""

    return str(value).strip()


def question_answer_is_correct(
    question_type: str,
    correct_answer: Any,
    student_answer: Any,
) -> bool:
    """
    Проверяет, совпадает ли ответ студента с правильным ответом вопроса.

    Args:
        question_type: Тип вопроса.
        correct_answer: Правильный ответ из БД.
        student_answer: Ответ студента из попытки.

    Returns:
        bool: `True`, если ответ засчитывается полностью.

    Notes:
        Частичный балл за `multiple_choice` не начисляется; `short_text`
        сравнивается без учёта регистра и крайних пробелов.

    Examples:
        >>> question_answer_is_correct("short_text", "Python", " python ")
        True
    """

    if question_type == QUESTION_SHORT_TEXT:
        expected: str = str(correct_answer).strip().casefold()
        actual: str = str(student_answer).strip().casefold() if student_answer is not None else ""
        return expected == actual

    if question_type == QUESTION_SINGLE_CHOICE:
        return str(student_answer).strip() == str(correct_answer).strip()

    if question_type == QUESTION_MULTIPLE_CHOICE:
        expected_set: set[str] = {str(item).strip() for item in (correct_answer or [])}
        actual_value: Any = normalize_quiz_answer(student_answer)
        actual_set: set[str] = set(actual_value) if isinstance(actual_value, list) else set()
        return expected_set == actual_set

    return False


def evaluate_quiz_answers(
    questions: list[Any],
    answers: dict[str, Any],
) -> tuple[int, int, int]:
    """
    Автоматически проверяет ответы попытки и считает процент.

    Args:
        questions: Список вопросов теста (ORM-модели или объекты с полями
            `id`, `type`, `correct_answer`, `points`).
        answers: Ответы студента по строковому UUID вопроса.

    Returns:
        tuple[int, int, int]: Набранные баллы, максимальные баллы и процент (0–100).

    Notes:
        Если вопросов нет или сумма баллов равна нулю, процент равен 0.

    Examples:
        >>> earned, total, percent = evaluate_quiz_answers(questions, {"id": "ответ"})
    """
    earned: int = 0
    total: int = 0

    for question in questions:
        points: int = int(question.points)
        total += points
        student_answer: Any = answers.get(str(question.id))

        if question_answer_is_correct(question.type, question.correct_answer, student_answer):
            earned += points

    percent: int = int(round(earned * 100 / total)) if total > 0 else 0

    return earned, total, percent


def ensure_submission_before_deadline_or_allowed(
    due_at: datetime,
    allow_late: bool,
    now: datetime | None = None,
) -> bool:
    """
    Проверяет допустимость сдачи задания по сроку.

    Args:
        due_at: Срок сдачи задания (UTC).
        allow_late: Признак разрешения поздней сдачи.
        now: Необязательное текущее время UTC.

    Returns:
        bool: `True`, если сдача просрочена (для флага `is_late`).

    Raises:
        ConflictError: Если срок прошёл и `allow_late` выключен
            (`deadline_passed`).

    Notes:
        Равное сроку время просрочкой не считается.

    Examples:
        >>> is_late = ensure_submission_before_deadline_or_allowed(due_at, False)
    """
    current_time: datetime = normalize_learn_utc(now) if now is not None else datetime.now(UTC)
    is_late: bool = current_time > normalize_learn_utc(due_at)

    if is_late and not allow_late:
        raise ConflictError("Срок сдачи задания истёк.", code="deadline_passed")

    return is_late


def is_quiz_available_at(available_from: datetime | None, available_until: datetime | None, now: datetime) -> bool:
    """
    Проверяет попадание момента в окно доступности теста.

    Args:
        available_from: Начало окна доступности или `None`.
        available_until: Конец окна доступности или `None`.
        now: Проверяемый момент (UTC).

    Returns:
        bool: `True`, если окно открыто.

    Notes:
        Границы окна включительные.

    Examples:
        >>> is_quiz_available_at(None, None, datetime.now(UTC))
        True
    """
    current_time: datetime = normalize_learn_utc(now)
    is_too_early: bool = available_from is not None and current_time < normalize_learn_utc(available_from)
    is_too_late: bool = available_until is not None and current_time > normalize_learn_utc(available_until)

    return not is_too_early and not is_too_late


def compute_attempt_expires_at(
    started_at: datetime,
    time_limit_minutes: int | None,
    available_until: datetime | None,
    default_ttl_hours: int,
) -> datetime:
    """
    Вычисляет момент истечения попытки теста.

    Args:
        started_at: Время начала попытки (UTC).
        time_limit_minutes: Лимит времени теста в минутах или `None`.
        available_until: Конец окна доступности теста или `None`.
        default_ttl_hours: Резервный срок жизни попытки в часах.

    Returns:
        datetime: Момент истечения попытки в UTC.

    Notes:
        Приоритет: `time_limit_minutes` → `available_until` → резервный TTL.

    Examples:
        >>> expires_at = compute_attempt_expires_at(start, 30, None, 24)
    """

    base: datetime = normalize_learn_utc(started_at)

    if time_limit_minutes is not None:
        expires_at: datetime = base + timedelta(minutes=time_limit_minutes)

        if available_until is not None:
            return min(expires_at, normalize_learn_utc(available_until))

        return expires_at

    if available_until is not None:
        return normalize_learn_utc(available_until)

    return base + timedelta(hours=default_ttl_hours)


async def read_upload_bytes(upload: UploadFile, *, max_size_mb: int) -> bytes:
    """
    Читает загруженный файл с ограничением размера.

    Args:
        upload: Объект `UploadFile` из FastAPI.
        max_size_mb: Максимальный размер файла в мегабайтах.

    Returns:
        bytes: Содержимое файла.

    Raises:
        FileTooLargeError: Если содержимое превышает лимит.
        InvalidFileError: Если файл пуст.

    Notes:
        Чтение останавливается на `max_size_mb + 1` байте, чтобы не держать
        в памяти слишком большой файл.

    Examples:
        >>> data = await read_upload_bytes(upload, max_size_mb=20)
    """
    limit_bytes: int = max(1, max_size_mb) * BYTES_IN_MEGABYTE
    chunk: bytes = await upload.read(limit_bytes + 1)

    if len(chunk) > limit_bytes:
        raise FileTooLargeError(details={"max_size_mb": max_size_mb})

    if not chunk:
        raise UnprocessableError("Файл пуст.", code="invalid_file")

    return chunk


async def store_uploaded_bytes(
    data: bytes, *, max_size_mb: int, filename: str, mime_type: str | None
) -> tuple[str, Any]:
    """
    Проверяет и сохраняет загруженный файл в локальное хранилище.

    Args:
        data: Содержимое файла.
        max_size_mb: Максимальный размер файла в мегабайтах.
        filename: Исходное имя файла.
        mime_type: Заявленный MIME-тип из загрузки.

    Returns:
        tuple[str, Any]: Ключ хранения и результат `ValidatedFile`.

    Raises:
        UnsupportedFileTypeError: Если MIME-тип или расширение не разрешены.
        FileTooLargeError: Если файл превышает лимит.

    Notes:
        Ключ хранения формируется случайно (`UUID + расширение`), запись
        выполняется в отдельном потоке.

    Examples:
        >>> key, validated = store_uploaded_bytes(data, max_size_mb=20, filename="doc.pdf", mime_type="application/pdf")
    """
    validated: Any = validate_file_upload(
        filename or "",
        mime_type or "application/octet-stream",
        len(data),
        max_size_mb=max_size_mb,
    )
    storage_key: str = build_storage_key(validated.extension)
    path: Path = resolve_storage_path(storage_key)
    await asyncio.to_thread(_write_storage_file, path, data)

    return storage_key, validated


def _write_storage_file(path: Path, data: bytes) -> None:
    """Записывает байты файла в хранилище, создавая каталог загрузок."""
    ensure_upload_dir()
    path.write_bytes(data)


async def read_stored_bytes(storage_key: str) -> bytes:
    """
    Читает файл из локального хранилища по ключу.

    Args:
        storage_key: Ключ хранения файла.

    Returns:
        bytes: Содержимое файла.

    Raises:
        NotFoundError: Если файл отсутствует в хранилище.

    Notes:
        Чтение выполняется в отдельном потоке.

    Examples:
        >>> data = await read_stored_bytes(storage_key)
    """
    path: Path = resolve_storage_path(storage_key)

    if not await asyncio.to_thread(path.is_file):
        raise NotFoundError()

    return await asyncio.to_thread(path.read_bytes)


async def delete_stored_file_best_effort(storage_key: str | None) -> None:
    """
    Удаляет файл из хранилища, игнорируя ошибки.

    Args:
        storage_key: Ключ хранения файла или `None`.

    Notes:
        Используется при замене файла сдачи или удалении сущности.

    Examples:
        >>> await delete_stored_file_best_effort(storage_key)
    """

    if not storage_key:
        return

    try:
        path: Path = resolve_storage_path(storage_key)
        await asyncio.to_thread(_unlink_if_exists, path)
    except Exception:
        return


def _unlink_if_exists(path: Path) -> None:
    """Удаляет файл, если он существует."""
    with suppress(OSError):
        path.unlink(missing_ok=True)


__all__ = [
    "compute_attempt_expires_at",
    "delete_stored_file_best_effort",
    "ensure_submission_before_deadline_or_allowed",
    "evaluate_quiz_answers",
    "is_quiz_available_at",
    "normalize_learn_utc",
    "normalize_quiz_answer",
    "question_answer_is_correct",
    "read_stored_bytes",
    "read_upload_bytes",
    "store_uploaded_bytes",
    "validate_choice_options",
    "validate_multiple_choice_answer",
    "validate_question_payload",
    "validate_short_text_answer",
    "validate_single_choice_answer",
]
