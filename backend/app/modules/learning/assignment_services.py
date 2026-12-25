"""
Сервисы заданий, сдач и оценивания модуля learning.
"""

from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from fastapi import UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import (
    ConflictError,
    CreatedVia,
    ForbiddenError,
    NotFoundError,
    UnprocessableError,
    UserRole,
    build_file_response_headers,
    settings,
)
from app.modules.groups import Group, get_group_or_404
from app.modules.identity import User
from app.modules.notifications import add_outbox_event

from .access import (
    ensure_learning_group_reader,
    ensure_learning_group_writer,
    ensure_student_active_in_group,
    validate_plan_item_for_course,
)
from .consts import ASSIGNMENT_GRADED_EVENT_TYPE, SUBMISSION_GRADED_STATUS
from .models import Assignment, Submission
from .schemas import AssignmentCreateRequest, AssignmentResponse, SubmissionGradeRequest, SubmissionResponse
from .utils import (
    delete_stored_file_best_effort,
    ensure_submission_before_deadline_or_allowed,
    normalize_learn_utc,
    read_stored_bytes,
    read_upload_bytes,
    store_uploaded_bytes,
)

SUBMISSION_CONTENT_FALLBACK_NAME: str = "submission"


async def get_assignment_or_404(session: AsyncSession, assignment_id: UUID) -> Assignment:
    """
    Возвращает задание по UUID или выбрасывает `404`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        assignment_id: UUID задания.

    Returns:
        Assignment: Найденное задание.

    Raises:
        NotFoundError: Если задание не существует.

    Notes:
        Используется сдачей, оцениванием и просмотром сдач.

    Examples:
        >>> assignment = await get_assignment_or_404(session, assignment_id)
    """
    statement: Any = select(Assignment).where(Assignment.id == assignment_id)
    result: Any = await session.execute(statement)
    assignment: Assignment | None = result.scalar_one_or_none()

    if assignment is None:
        raise NotFoundError()

    return assignment


async def list_group_assignments(
    session: AsyncSession,
    actor: User,
    group_id: UUID,
) -> list[AssignmentResponse]:
    """
    Возвращает задания группы, доступные пользователю.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Сотрудник или активный студент группы.
        group_id: UUID группы.

    Returns:
        list[AssignmentResponse]: Задания группы по сроку сдачи.

    Raises:
        NotFoundError: Если группа недоступна пользователю.
        ForbiddenError: Если роль не имеет доступа к заданиям.

    Notes:
        Родители и посторонние студенты получают отказ.

    Examples:
        >>> assignments = await list_group_assignments(session, actor, group_id)
    """
    group: Group = await ensure_learning_group_reader(session, actor, group_id)
    statement: Any = (
        select(Assignment).where(Assignment.group_id == group.id).order_by(Assignment.due_at, Assignment.created_at)
    )
    result: Any = await session.execute(statement)

    return [AssignmentResponse.model_validate(item) for item in result.scalars().all()]


async def create_assignment(
    session: AsyncSession,
    actor: User,
    group_id: UUID,
    payload: AssignmentCreateRequest,
) -> AssignmentResponse:
    """
    Создаёт задание группы.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Преподаватель группы или управляющий сотрудник.
        group_id: UUID группы.
        payload: Параметры задания.

    Returns:
        AssignmentResponse: Созданное задание.

    Raises:
        NotFoundError: Если группа или тема плана не найдены.
        ForbiddenError: Если нет прав на создание задания.
        UnprocessableError: Если название пустое или тема плана относится
            к другому курсу.

    Notes:
        Срок сдачи приводится к UTC; дата в прошлом допустима для переноса
        старых заданий.

    Examples:
        >>> assignment = await create_assignment(session, actor, group_id, payload)
    """
    group: Group = await ensure_learning_group_writer(session, actor, group_id)
    title: str = payload.title.strip()

    if not title:
        raise UnprocessableError("Название задания не может быть пустым.", code="invalid_assignment_title")

    await validate_plan_item_for_course(session, payload.plan_item_id, group.course_id)
    assignment: Assignment = Assignment(
        group_id=group.id,
        plan_item_id=payload.plan_item_id,
        title=title,
        description=payload.description.strip() if payload.description is not None else None,
        due_at=normalize_learn_utc(payload.due_at),
        max_score=payload.max_score,
        allow_late=payload.allow_late,
        created_by=actor.id,
        created_via=CreatedVia.WEB.value,
    )
    session.add(assignment)
    await session.commit()
    await session.refresh(assignment)

    return AssignmentResponse.model_validate(assignment)


async def find_student_submission(
    session: AsyncSession,
    assignment_id: UUID,
    student_id: UUID,
) -> Submission | None:
    """
    Находит сдачу студента по заданию.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        assignment_id: UUID задания.
        student_id: UUID студента.

    Returns:
        Submission | None: Сдача или `None`.

    Notes:
        Пара `(assignment_id, student_id)` уникальна.

    Examples:
        >>> submission = await find_student_submission(session, assignment_id, student_id)
    """
    statement: Any = select(Submission).where(
        Submission.assignment_id == assignment_id,
        Submission.student_id == student_id,
    )
    result: Any = await session.execute(statement)
    submission: Submission | None = result.scalar_one_or_none()

    return submission


async def prepare_submission_file(upload: UploadFile | None) -> tuple[str, Any] | None:
    """
    Проверяет и сохраняет файл сдачи, если он передан.

    Args:
        upload: Загруженный файл или `None`.

    Returns:
        tuple[str, Any] | None: Ключ хранения и результат валидации или `None`.

    Raises:
        FileTooLargeError: Если файл превышает `SUBMISSION_MAX_FILE_SIZE_MB`.
        UnsupportedFileTypeError: Если MIME/расширение не разрешены.
        UnprocessableError: Если файл пуст.

    Notes:
        Пустое имя файла формы считается отсутствием файла.

    Examples:
        >>> prepared = await prepare_submission_file(upload)
    """

    if upload is None or not upload.filename:
        return None

    data: bytes = await read_upload_bytes(upload, max_size_mb=settings.submission_max_file_size_mb)

    return await store_uploaded_bytes(
        data,
        max_size_mb=settings.submission_max_file_size_mb,
        filename=upload.filename,
        mime_type=upload.content_type,
    )


def apply_submission_payload(
    submission: Submission,
    *,
    text_answer: str | None,
    file_data: tuple[str, Any] | None,
    is_late: bool,
    now: datetime,
) -> None:
    """
    Применяет новые данные сдачи к ORM-модели.

    Args:
        submission: Изменяемая сдача.
        text_answer: Очищенный текст ответа или `None`.
        file_data: Подготовленный файл (ключ, ValidatedFile) или `None`.
        is_late: Признак просроченной сдачи.
        now: Время отправки (UTC).

    Notes:
        Если новый файл не передан, прежний файл сдачи сохраняется.

    Examples:
        >>> apply_submission_payload(submission, text_answer="Ответ", file_data=None, is_late=False, now=now)
    """
    submission.text_answer = text_answer
    submission.is_late = is_late
    submission.submitted_at = now

    if file_data is not None:
        storage_key: str = file_data[0]
        validated: Any = file_data[1]
        submission.file_key = storage_key
        submission.original_filename = validated.sanitized_filename
        submission.mime_type = validated.mime_type
        submission.size_bytes = validated.size_bytes


def normalize_submission_text(text_answer: str | None) -> str | None:
    """
    Очищает текстовый ответ студента.

    Args:
        text_answer: Текст ответа или `None`.

    Returns:
        str | None: Очищенный непустой текст или `None`.

    Notes:
        Пустая строка после очистки считается отсутствием текста.

    Examples:
        >>> normalize_submission_text("  Ответ  ")
        'Ответ'
    """

    if text_answer is None:
        return None

    cleaned: str = text_answer.strip()

    return cleaned or None


def ensure_submission_editable(existing: Submission | None) -> None:
    """
    Проверяет, что сдача ещё не оценена.

    Args:
        existing: Существующая сдача или `None`.

    Raises:
        ConflictError: С кодом `already_graded`, если сдача уже оценена.

    Notes:
        Вызывается до сохранения нового файла, чтобы не создавать лишних файлов.

    Examples:
        >>> ensure_submission_editable(existing)
    """

    if existing is not None and existing.status == SUBMISSION_GRADED_STATUS:
        raise ConflictError("Сдача уже оценена и не может быть изменена.", code="already_graded")


def ensure_submission_has_content(
    cleaned_text: str | None,
    file_data: tuple[str, Any] | None,
    existing: Submission | None,
) -> None:
    """
    Проверяет наличие текста или файла в сдаче.

    Args:
        cleaned_text: Очищенный текст ответа или `None`.
        file_data: Подготовленный новый файл или `None`.
        existing: Существующая сдача или `None`.

    Raises:
        UnprocessableError: Если нет ни текста, ни файла (ни нового, ни прежнего).

    Notes:
        Повторная сдача без текста и нового файла допустима, если у сдачи уже
        был файл.

    Examples:
        >>> ensure_submission_has_content("Ответ", None, None)
    """

    has_old_file: bool = existing is not None and existing.file_key is not None

    if cleaned_text is None and file_data is None and not has_old_file:
        raise UnprocessableError("Нужно передать текст ответа или файл.", code="submission_content_required")


async def submit_assignment(
    session: AsyncSession,
    actor: User,
    assignment_id: UUID,
    *,
    text_answer: str | None,
    upload: UploadFile | None,
) -> SubmissionResponse:
    """
    Создаёт или перезаписывает сдачу задания студентом.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Активный студент группы задания.
        assignment_id: UUID задания.
        text_answer: Необязательный текстовый ответ.
        upload: Необязательный файл сдачи.

    Returns:
        SubmissionResponse: Созданная или обновлённая сдача.

    Raises:
        NotFoundError: Если задание не найдено или студент не зачислен в группу.
        ConflictError: Если срок истёк без `allow_late` (`deadline_passed`)
            или сдача уже оценена (`already_graded`).
        UnprocessableError: Если не передан ни текст, ни файл.

    Notes:
        Повторная сдача до оценки перезаписывает содержимое и время отправки;
        после оценки возвращается `409 already_graded`.

    Examples:
        >>> response = await submit_assignment(session, actor, assignment_id, text_answer="Ответ", upload=None)
    """
    assignment: Assignment = await get_assignment_or_404(session, assignment_id)
    group: Group = await get_group_or_404(session, assignment.group_id)
    await ensure_student_active_in_group(session, actor, group)
    now: datetime = datetime.now(UTC)
    is_late: bool = ensure_submission_before_deadline_or_allowed(assignment.due_at, assignment.allow_late, now)
    existing: Submission | None = await find_student_submission(session, assignment.id, actor.id)
    ensure_submission_editable(existing)
    cleaned_text: str | None = normalize_submission_text(text_answer)
    file_data: tuple[str, Any] | None = await prepare_submission_file(upload)
    ensure_submission_has_content(cleaned_text, file_data, existing)
    old_file_key: str | None = existing.file_key if existing is not None else None
    new_file_key: str | None = file_data[0] if file_data is not None else None

    if existing is None:
        submission: Submission = Submission(
            assignment_id=assignment.id,
            student_id=actor.id,
            status="submitted",
        )
        session.add(submission)
    else:
        submission = existing

    apply_submission_payload(submission, text_answer=cleaned_text, file_data=file_data, is_late=is_late, now=now)
    await session.commit()
    await session.refresh(submission)

    if old_file_key and file_data is not None and old_file_key != new_file_key:
        await delete_stored_file_best_effort(old_file_key)

    return SubmissionResponse.model_validate(submission)


async def list_assignment_submissions(
    session: AsyncSession,
    actor: User,
    assignment_id: UUID,
) -> list[SubmissionResponse]:
    """
    Возвращает сдачи задания для преподавателя или управляющего сотрудника.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Преподаватель группы или управляющий сотрудник.
        assignment_id: UUID задания.

    Returns:
        list[SubmissionResponse]: Сдачи в порядке отправки.

    Raises:
        NotFoundError: Если задание не найдено или группа не видима.
        ForbiddenError: Если нет прав на просмотр сдач группы.

    Notes:
        Родители и студенты не видят чужие сдачи.

    Examples:
        >>> submissions = await list_assignment_submissions(session, actor, assignment_id)
    """
    assignment: Assignment = await get_assignment_or_404(session, assignment_id)
    await ensure_learning_group_writer(session, actor, assignment.group_id)
    statement: Any = (
        select(Submission)
        .where(Submission.assignment_id == assignment.id)
        .order_by(Submission.submitted_at, Submission.student_id)
    )
    result: Any = await session.execute(statement)

    return [SubmissionResponse.model_validate(item) for item in result.scalars().all()]


async def get_own_submission(
    session: AsyncSession,
    actor: User,
    assignment_id: UUID,
) -> SubmissionResponse:
    """
    Возвращает сдачу студента по заданию.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Активный студент группы задания.
        assignment_id: UUID задания.

    Returns:
        SubmissionResponse: Собственная сдача студента.

    Raises:
        NotFoundError: Если задание не найдено, студент не в группе или сдачи нет.

    Notes:
        Используется студентом для просмотра статуса и оценки.

    Examples:
        >>> submission = await get_own_submission(session, actor, assignment_id)
    """
    assignment: Assignment = await get_assignment_or_404(session, assignment_id)
    group: Group = await get_group_or_404(session, assignment.group_id)
    await ensure_student_active_in_group(session, actor, group)
    submission: Submission | None = await find_student_submission(session, assignment.id, actor.id)

    if submission is None:
        raise NotFoundError()

    return SubmissionResponse.model_validate(submission)


async def grade_submission(
    session: AsyncSession,
    actor: User,
    submission_id: UUID,
    payload: SubmissionGradeRequest,
) -> SubmissionResponse:
    """
    Оценивает сдачу задания преподавателем или управляющим сотрудником.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Преподаватель группы или управляющий сотрудник.
        submission_id: UUID сдачи.
        payload: Балл и обратная связь.

    Returns:
        SubmissionResponse: Оценённая сдача.

    Raises:
        NotFoundError: Если сдача или задание не найдены.
        ForbiddenError: Если нет прав на оценивание.
        UnprocessableError: Если балл вне диапазона `0..max_score`.

    Notes:
        Ставит статус `graded` и пишет событие `assignment.graded` в outbox.

    Examples:
        >>> response = await grade_submission(session, actor, submission_id, payload)
    """
    submission: Submission = await get_submission_or_404(session, submission_id)
    assignment: Assignment = await get_assignment_or_404(session, submission.assignment_id)
    await ensure_learning_group_writer(session, actor, assignment.group_id)

    if payload.score < 0 or payload.score > assignment.max_score:
        raise UnprocessableError(
            f"Балл должен быть в диапазоне 0..{assignment.max_score}.",
            code="score_out_of_range",
        )

    submission.score = payload.score
    submission.feedback = payload.feedback.strip() if payload.feedback is not None else None
    submission.graded_by = actor.id
    submission.graded_at = datetime.now(UTC)
    submission.status = SUBMISSION_GRADED_STATUS
    await add_outbox_event(
        session,
        event_type=ASSIGNMENT_GRADED_EVENT_TYPE,
        payload={
            "assignment_id": str(assignment.id),
            "group_id": str(assignment.group_id),
            "submission_id": str(submission.id),
            "student_id": str(submission.student_id),
            "score": payload.score,
            "max_score": assignment.max_score,
        },
    )
    await session.commit()
    await session.refresh(submission)

    return SubmissionResponse.model_validate(submission)


async def get_submission_or_404(session: AsyncSession, submission_id: UUID) -> Submission:
    """
    Возвращает сдачу по UUID или выбрасывает `404`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        submission_id: UUID сдачи.

    Returns:
        Submission: Найденная сдача.

    Raises:
        NotFoundError: Если сдача не существует.

    Notes:
        Используется оцениванием и скачиванием файла сдачи.

    Examples:
        >>> submission = await get_submission_or_404(session, submission_id)
    """
    statement: Any = select(Submission).where(Submission.id == submission_id)
    result: Any = await session.execute(statement)
    submission: Submission | None = result.scalar_one_or_none()

    if submission is None:
        raise NotFoundError()

    return submission


async def download_submission_file(
    session: AsyncSession,
    actor: User,
    submission_id: UUID,
) -> tuple[bytes, dict[str, str], str]:
    """
    Возвращает файл сдачи задания с проверкой доступа.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Преподаватель/управляющий сотрудник или студент-владелец сдачи.
        submission_id: UUID сдачи.

    Returns:
        tuple[bytes, dict[str, str], str]: Байты файла, заголовки ответа и MIME-тип.

    Raises:
        NotFoundError: Если сдача/задание не найдены, у сдачи нет файла или
            чужой студент пытается скачать файл.
        ForbiddenError: Если роль не имеет доступа к файлам сдач.

    Notes:
        Родители файлы сдач не видят; чужие студенты получают `404`.

    Examples:
        >>> data, headers, media_type = await download_submission_file(session, actor, submission_id)
    """
    submission: Submission = await get_submission_or_404(session, submission_id)
    assignment: Assignment = await get_assignment_or_404(session, submission.assignment_id)
    group: Group = await get_group_or_404(session, assignment.group_id)
    staff_roles: frozenset[str] = frozenset(
        {
            UserRole.ADMIN.value,
            UserRole.DIRECTOR.value,
            UserRole.ACADEMIC_HEAD.value,
            UserRole.TEACHER.value,
        }
    )

    if actor.role in staff_roles:
        await ensure_learning_group_writer(session, actor, group.id)
    elif actor.role == UserRole.STUDENT.value:
        if submission.student_id != actor.id:
            raise NotFoundError()

        await ensure_student_active_in_group(session, actor, group)
    else:
        raise ForbiddenError()

    if not submission.file_key:
        raise NotFoundError()

    data: bytes = await read_stored_bytes(submission.file_key)
    filename: str = submission.original_filename or SUBMISSION_CONTENT_FALLBACK_NAME
    mime_type: str = submission.mime_type or "application/octet-stream"
    headers: dict[str, str] = build_file_response_headers(filename, mime_type)

    return data, headers, mime_type


__all__ = [
    "apply_submission_payload",
    "create_assignment",
    "download_submission_file",
    "find_student_submission",
    "get_assignment_or_404",
    "get_own_submission",
    "get_submission_or_404",
    "grade_submission",
    "list_assignment_submissions",
    "list_group_assignments",
    "prepare_submission_file",
    "submit_assignment",
]
