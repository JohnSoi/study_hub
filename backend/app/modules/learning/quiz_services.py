"""
Сервисы тестов, вопросов и попыток прохождения модуля learning.
"""

import random
from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import ConflictError, CreatedVia, NotFoundError, UnprocessableError, UserRole
from app.modules.groups import Group, get_group_or_404
from app.modules.identity import User
from app.modules.notifications import add_outbox_event

from .access import (
    ensure_learning_group_reader,
    ensure_learning_group_writer,
    ensure_student_active_in_group,
    validate_plan_item_for_course,
)
from .consts import (
    QUIZ_DEFAULT_ATTEMPT_TTL_HOURS,
    QUIZ_DRAFT_STATUS,
    QUIZ_PUBLISHED_EVENT_TYPE,
    QUIZ_PUBLISHED_STATUS,
)
from .models import Quiz, QuizAttempt, QuizQuestion
from .schemas import (
    QuizAttemptResultResponse,
    QuizAttemptStartResponse,
    QuizAttemptSubmitRequest,
    QuizCreateRequest,
    QuizDetailResponse,
    QuizQuestionInput,
    QuizQuestionResponse,
    QuizResponse,
    QuizStudentQuestionResponse,
    QuizUpdateRequest,
)
from .types import QuizAttemptStatus, QuizStatus
from .utils import (
    compute_attempt_expires_at,
    evaluate_quiz_answers,
    is_quiz_available_at,
    normalize_learn_utc,
    validate_question_payload,
)


async def get_quiz_or_404(session: AsyncSession, quiz_id: UUID) -> Quiz:
    """
    Возвращает тест по UUID или выбрасывает `404`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        quiz_id: UUID теста.

    Returns:
        Quiz: Найденный тест.

    Raises:
        NotFoundError: Если тест не существует.

    Notes:
        Используется всеми сервисами работы с тестами.

    Examples:
        >>> quiz = await get_quiz_or_404(session, quiz_id)
    """
    statement: Any = select(Quiz).where(Quiz.id == quiz_id)
    result: Any = await session.execute(statement)
    quiz: Quiz | None = result.scalar_one_or_none()

    if quiz is None:
        raise NotFoundError()

    return quiz


async def get_quiz_attempt_or_404(session: AsyncSession, attempt_id: UUID) -> QuizAttempt:
    """
    Возвращает попытку теста по UUID или выбрасывает `404`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        attempt_id: UUID попытки.

    Returns:
        QuizAttempt: Найденная попытка.

    Raises:
        NotFoundError: Если попытка не существует.

    Notes:
        Доступ к чужой попытке дополнительно проверяется сервисом.

    Examples:
        >>> attempt = await get_quiz_attempt_or_404(session, attempt_id)
    """
    statement: Any = select(QuizAttempt).where(QuizAttempt.id == attempt_id)
    result: Any = await session.execute(statement)
    attempt: QuizAttempt | None = result.scalar_one_or_none()

    if attempt is None:
        raise NotFoundError()

    return attempt


async def list_quiz_questions(session: AsyncSession, quiz_id: UUID) -> list[QuizQuestion]:
    """
    Возвращает вопросы теста в порядке позиций.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        quiz_id: UUID теста.

    Returns:
        list[QuizQuestion]: Вопросы теста.

    Notes:
        Правильные ответы возвращаются только внутренним сервисам.

    Examples:
        >>> questions = await list_quiz_questions(session, quiz_id)
    """
    statement: Any = (
        select(QuizQuestion)
        .where(QuizQuestion.quiz_id == quiz_id)
        .order_by(QuizQuestion.position, QuizQuestion.created_at)
    )
    result: Any = await session.execute(statement)

    return list(result.scalars().all())


async def list_group_quizzes(
    session: AsyncSession,
    actor: User,
    group_id: UUID,
) -> list[QuizResponse]:
    """
    Возвращает тесты группы с учётом роли пользователя.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Сотрудник или активный студент группы.
        group_id: UUID группы.

    Returns:
        list[QuizResponse]: Тесты группы; студент видит только опубликованные.

    Raises:
        NotFoundError: Если группа недоступна пользователю.
        ForbiddenError: Если роль не имеет доступа к тестам.

    Notes:
        Правильные ответы и вопросы в список не входят.

    Examples:
        >>> quizzes = await list_group_quizzes(session, actor, group_id)
    """
    group: Group = await ensure_learning_group_reader(session, actor, group_id)
    statement: Any = select(Quiz).where(Quiz.group_id == group.id).order_by(Quiz.created_at)

    if actor.role == UserRole.STUDENT.value:
        statement = statement.where(Quiz.status == QUIZ_PUBLISHED_STATUS)

    result: Any = await session.execute(statement)

    return [QuizResponse.model_validate(item) for item in result.scalars().all()]


def validate_quiz_window(
    available_from: datetime | None,
    available_until: datetime | None,
) -> tuple[datetime | None, datetime | None]:
    """
    Проверяет и нормализует окно доступности теста.

    Args:
        available_from: Начало окна или `None`.
        available_until: Конец окна или `None`.

    Returns:
        tuple[datetime | None, datetime | None]: Нормализованные границы в UTC.

    Raises:
        UnprocessableError: Если конец окна не позже начала.

    Notes:
        Используется созданием и обновлением теста.

    Examples:
        >>> start, end = validate_quiz_window(None, None)
    """
    start: datetime | None = normalize_learn_utc(available_from) if available_from is not None else None
    end: datetime | None = normalize_learn_utc(available_until) if available_until is not None else None

    if start is not None and end is not None and end <= start:
        raise UnprocessableError("Конец окна доступности должен быть позже начала.", code="invalid_available_window")

    return start, end


async def create_quiz(
    session: AsyncSession,
    actor: User,
    group_id: UUID,
    payload: QuizCreateRequest,
) -> QuizResponse:
    """
    Создаёт тест группы в статусе черновика или архива.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Преподаватель группы или управляющий сотрудник.
        group_id: UUID группы.
        payload: Параметры теста.

    Returns:
        QuizResponse: Созданный тест.

    Raises:
        NotFoundError: Если группа или тема плана не найдены.
        ForbiddenError: Если нет прав на создание теста.
        ConflictError: Если попытаться сразу опубликовать тест без вопросов.
        UnprocessableError: Если название пустое, окно недоступности
            некорректно или тема плана чужая курсу.

    Notes:
        Публикация без вопросов невозможна: тест создаётся черновиком и
        публикуется через `PATCH /quizzes/{id}` после добавления вопросов.

    Examples:
        >>> quiz = await create_quiz(session, actor, group_id, payload)
    """
    group: Group = await ensure_learning_group_writer(session, actor, group_id)
    title: str = payload.title.strip()

    if not title:
        raise UnprocessableError("Название теста не может быть пустым.", code="invalid_quiz_title")

    if payload.status == QuizStatus.PUBLISHED:
        raise ConflictError("Сначала добавьте вопросы, затем публикуйте тест.", code="quiz_has_no_questions")

    await validate_plan_item_for_course(session, payload.plan_item_id, group.course_id)
    start, end = validate_quiz_window(payload.available_from, payload.available_until)
    quiz: Quiz = Quiz(
        group_id=group.id,
        plan_item_id=payload.plan_item_id,
        title=title,
        description=payload.description.strip() if payload.description is not None else None,
        time_limit_minutes=payload.time_limit_minutes,
        max_attempts=payload.max_attempts,
        passing_score=payload.passing_score,
        shuffle_questions=payload.shuffle_questions,
        available_from=start,
        available_until=end,
        status=payload.status.value,
        created_by=actor.id,
        created_via=CreatedVia.WEB.value,
    )
    session.add(quiz)
    await session.commit()
    await session.refresh(quiz)

    return QuizResponse.model_validate(quiz)


def apply_quiz_identity_updates(quiz: Quiz, updates: dict[str, Any]) -> None:
    """
    Применяет изменения названия, описания и темы плана теста.

    Args:
        quiz: Изменяемый тест.
        updates: Словарь изменённых полей.

    Notes:
        Используется `update_quiz`.

    Examples:
        >>> apply_quiz_identity_updates(quiz, {"title": "Новый тест"})
    """

    if "title" in updates and updates["title"] is not None:
        quiz.title = str(updates["title"]).strip()

    if "description" in updates:
        quiz.description = updates["description"].strip() if updates["description"] is not None else None

    if "plan_item_id" in updates:
        quiz.plan_item_id = updates["plan_item_id"]


def apply_quiz_settings_updates(quiz: Quiz, updates: dict[str, Any]) -> None:
    """
    Применяет изменения параметров прохождения теста.

    Args:
        quiz: Изменяемый тест.
        updates: Словарь изменённых полей.

    Notes:
        Поддерживает `time_limit_minutes`, `max_attempts`, `passing_score`
        и `shuffle_questions`.

    Examples:
        >>> apply_quiz_settings_updates(quiz, {"max_attempts": 2})
    """

    if "time_limit_minutes" in updates:
        quiz.time_limit_minutes = updates["time_limit_minutes"]

    if "max_attempts" in updates and updates["max_attempts"] is not None:
        quiz.max_attempts = int(updates["max_attempts"])

    if "passing_score" in updates and updates["passing_score"] is not None:
        quiz.passing_score = int(updates["passing_score"])

    if "shuffle_questions" in updates and updates["shuffle_questions"] is not None:
        quiz.shuffle_questions = bool(updates["shuffle_questions"])


def apply_quiz_update_fields(quiz: Quiz, updates: dict[str, Any]) -> None:
    """
    Применяет подготовленные изменения полей теста к ORM-модели.

    Args:
        quiz: Изменяемый тест.
        updates: Словарь изменённых полей.

    Notes:
        Поддерживает title, description, plan_item_id, time_limit_minutes,
        max_attempts, passing_score, shuffle_questions, available_from/until,
        status.

    Examples:
        >>> apply_quiz_update_fields(quiz, {"title": "Новый тест"})
    """

    apply_quiz_identity_updates(quiz, updates)
    apply_quiz_settings_updates(quiz, updates)

    if "available_from" in updates:
        quiz.available_from = updates["available_from"]

    if "available_until" in updates:
        quiz.available_until = updates["available_until"]

    if "status" in updates and updates["status"] is not None:
        quiz.status = str(updates["status"])


async def update_quiz(
    session: AsyncSession,
    actor: User,
    quiz_id: UUID,
    payload: QuizUpdateRequest,
) -> QuizResponse:
    """
    Частично обновляет параметры теста и его статус.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Преподаватель группы или управляющий сотрудник.
        quiz_id: UUID теста.
        payload: Изменяемые поля теста.

    Returns:
        QuizResponse: Обновлённый тест.

    Raises:
        NotFoundError: Если тест или группа не видимы.
        ForbiddenError: Если нет прав на изменение теста.
        ConflictError: Если публикация не имеет вопросов.
        UnprocessableError: Если окно доступности некорректно или тема плана
            чужая курсу.

    Notes:
        При переходе в `published` пишет событие `quiz.published` в outbox.

    Examples:
        >>> quiz = await update_quiz(session, actor, quiz_id, payload)
    """
    quiz: Quiz = await get_quiz_or_404(session, quiz_id)
    group: Group = await get_group_or_404(session, quiz.group_id)
    await ensure_learning_group_writer(session, actor, group.id)
    updates: dict[str, Any] = payload.model_dump(exclude_unset=True)
    next_from: Any = updates.get("available_from", quiz.available_from)
    next_until: Any = updates.get("available_until", quiz.available_until)
    start, end = validate_quiz_window(next_from, next_until)

    if "plan_item_id" in updates:
        await validate_plan_item_for_course(session, updates["plan_item_id"], group.course_id)

    if "title" in updates and updates["title"] is not None and not str(updates["title"]).strip():
        raise UnprocessableError("Название теста не может быть пустым.", code="invalid_quiz_title")

    new_status: str | None = updates.get("status")
    old_status: str = quiz.status

    if new_status == QUIZ_PUBLISHED_STATUS:
        questions_count: int = await count_quiz_questions(session, quiz.id)

        if questions_count == 0:
            raise ConflictError("Нельзя опубликовать тест без вопросов.", code="quiz_has_no_questions")

    updates["available_from"] = start
    updates["available_until"] = end
    apply_quiz_update_fields(quiz, updates)

    if new_status == QUIZ_PUBLISHED_STATUS and old_status != QUIZ_PUBLISHED_STATUS:
        await add_outbox_event(
            session,
            event_type=QUIZ_PUBLISHED_EVENT_TYPE,
            payload={"quiz_id": str(quiz.id), "group_id": str(group.id)},
        )

    await session.commit()
    await session.refresh(quiz)

    return QuizResponse.model_validate(quiz)


async def count_quiz_questions(session: AsyncSession, quiz_id: UUID) -> int:
    """
    Считает количество вопросов теста.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        quiz_id: UUID теста.

    Returns:
        int: Количество вопросов теста.

    Notes:
        Используется проверкой публикации и подбором позиции вопроса.

    Examples:
        >>> count = await count_quiz_questions(session, quiz_id)
    """
    statement: Any = select(func.count()).select_from(QuizQuestion).where(QuizQuestion.quiz_id == quiz_id)
    result: Any = await session.execute(statement)

    return int(result.scalar_one())


async def add_quiz_question(
    session: AsyncSession,
    actor: User,
    quiz_id: UUID,
    payload: QuizQuestionInput,
) -> QuizQuestionResponse:
    """
    Добавляет вопрос в тест-черновик.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Преподаватель группы или управляющий сотрудник.
        quiz_id: UUID теста.
        payload: Тип, текст, варианты, правильный ответ и баллы.

    Returns:
        QuizQuestionResponse: Созданный вопрос с правильным ответом.

    Raises:
        NotFoundError: Если тест не найден.
        ForbiddenError: Если нет прав на изменение теста.
        ConflictError: Если тест не в статусе черновика (`quiz_not_draft`).
        UnprocessableError: Если параметры вопроса некорректны.

    Notes:
        Позиция вопроса назначается следующей за максимальной.

    Examples:
        >>> question = await add_quiz_question(session, actor, quiz_id, payload)
    """
    quiz: Quiz = await get_quiz_or_404(session, quiz_id)
    group: Group = await get_group_or_404(session, quiz.group_id)
    await ensure_learning_group_writer(session, actor, group.id)

    if quiz.status != QUIZ_DRAFT_STATUS:
        raise ConflictError("Добавлять вопросы можно только в тест-черновик.", code="quiz_not_draft")

    text: str = payload.text.strip()

    if not text:
        raise UnprocessableError("Текст вопроса не может быть пустым.", code="invalid_question_text")

    options, correct_answer = validate_question_payload(payload.type, payload.options, payload.correct_answer)
    next_position: int = await count_quiz_questions(session, quiz.id) + 1
    question: QuizQuestion = QuizQuestion(
        quiz_id=quiz.id,
        type=payload.type.value,
        text=text,
        options=options,
        correct_answer=correct_answer,
        points=payload.points,
        position=next_position,
    )
    session.add(question)
    await session.commit()
    await session.refresh(question)

    return QuizQuestionResponse.model_validate(question)


async def get_quiz_detail(session: AsyncSession, actor: User, quiz_id: UUID) -> QuizDetailResponse:
    """
    Возвращает тест с вопросами и правильными ответами для сотрудника.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Преподаватель группы или управляющий сотрудник.
        quiz_id: UUID теста.

    Returns:
        QuizDetailResponse: Тест и его вопросы с правильными ответами.

    Raises:
        NotFoundError: Если тест или группа не видимы.
        ForbiddenError: Если нет прав на просмотр вопросов теста.

    Notes:
        Студентам этот сервис недоступен (API ограничивает роли).

    Examples:
        >>> detail = await get_quiz_detail(session, actor, quiz_id)
    """
    quiz: Quiz = await get_quiz_or_404(session, quiz_id)
    await ensure_learning_group_writer(session, actor, quiz.group_id)
    questions: list[QuizQuestion] = await list_quiz_questions(session, quiz.id)
    base: QuizResponse = QuizResponse.model_validate(quiz)

    return QuizDetailResponse(
        **base.model_dump(),
        questions=[QuizQuestionResponse.model_validate(question) for question in questions],
    )


def build_student_questions(
    questions: list[QuizQuestion],
    *,
    shuffle: bool,
) -> list[QuizStudentQuestionResponse]:
    """
    Собирает вопросы теста для студента без правильных ответов.

    Args:
        questions: Вопросы теста.
        shuffle: Перемешивать ли порядок вопросов.

    Returns:
        list[QuizStudentQuestionResponse]: Вопросы без `correct_answer`.

    Notes:
        При перемешивании используется случайная перестановка копии списка.

    Examples:
        >>> items = build_student_questions(questions, shuffle=False)
    """
    ordered: list[QuizQuestion] = list(questions)

    if shuffle and len(ordered) > 1:
        random.shuffle(ordered)

    return [
        QuizStudentQuestionResponse(
            id=question.id,
            type=QuizQuestionResponse.model_validate(question).type,
            text=question.text,
            options=question.options,
            points=question.points,
            position=question.position,
        )
        for question in ordered
    ]


def build_attempt_start_response(
    attempt: QuizAttempt,
    questions: list[QuizQuestion],
    *,
    shuffle: bool,
) -> QuizAttemptStartResponse:
    """
    Собирает ответ начатой попытки с вопросами без правильных ответов.

    Args:
        attempt: ORM-модель попытки.
        questions: Вопросы теста.
        shuffle: Перемешивать ли вопросы.

    Returns:
        QuizAttemptStartResponse: Попытка и вопросы для студента.

    Notes:
        Используется при старте новой и возврате активной попытки.

    Examples:
        >>> response = build_attempt_start_response(attempt, questions, shuffle=False)
    """
    return QuizAttemptStartResponse(
        id=attempt.id,
        quiz_id=attempt.quiz_id,
        student_id=attempt.student_id,
        attempt_number=attempt.attempt_number,
        status=QuizAttemptStatus(attempt.status),
        started_at=attempt.started_at,
        expires_at=attempt.expires_at,
        completed_at=attempt.completed_at,
        answers=dict(attempt.answers or {}),
        score_percent=attempt.score_percent,
        passed=attempt.passed,
        questions=build_student_questions(questions, shuffle=shuffle),
    )


async def expire_stale_attempts(
    session: AsyncSession, quiz_id: UUID, student_id: UUID, now: datetime
) -> list[QuizAttempt]:
    """
    Помечает истёкшие активные попытки студента статусом `expired`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        quiz_id: UUID теста.
        student_id: UUID студента.
        now: Текущее время UTC.

    Returns:
        list[QuizAttempt]: Все попытки студента по тесту.

    Notes:
        Изменения выполняются без коммита до решения вызывающего сервиса.

    Examples:
        >>> attempts = await expire_stale_attempts(session, quiz_id, student_id, now)
    """
    statement: Any = (
        select(QuizAttempt)
        .where(QuizAttempt.quiz_id == quiz_id, QuizAttempt.student_id == student_id)
        .order_by(QuizAttempt.attempt_number)
    )
    result: Any = await session.execute(statement)
    attempts: list[QuizAttempt] = list(result.scalars().all())

    for attempt in attempts:
        if attempt.status == QuizAttemptStatus.IN_PROGRESS.value and normalize_learn_utc(attempt.expires_at) <= now:
            attempt.status = QuizAttemptStatus.EXPIRED.value

    return attempts


async def start_quiz_attempt(
    session: AsyncSession,
    actor: User,
    quiz_id: UUID,
) -> QuizAttemptStartResponse:
    """
    Начинает попытку прохождения теста или возвращает активную.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Активный студент группы теста.
        quiz_id: UUID теста.

    Returns:
        QuizAttemptStartResponse: Попытка с вопросами без правильных ответов.

    Raises:
        NotFoundError: Если тест не найден или студент не в группе.
        ConflictError: Если тест не опубликован (`quiz_not_published`),
            окно закрыто (`quiz_not_available`), лимит попыток исчерпан
            (`attempt_limit_reached`) или нет вопросов.

    Notes:
        Повторный старт при активной неистёкшей попытке возвращает её;
        истёкшие попытки помечаются `expired` и учитываются в лимите попыток.

    Examples:
        >>> response = await start_quiz_attempt(session, actor, quiz_id)
    """
    quiz: Quiz = await get_quiz_or_404(session, quiz_id)
    group: Group = await get_group_or_404(session, quiz.group_id)
    await ensure_student_active_in_group(session, actor, group)
    await ensure_learning_group_reader(session, actor, group.id)

    if quiz.status != QUIZ_PUBLISHED_STATUS:
        raise ConflictError("Тест не опубликован.", code="quiz_not_published")

    now: datetime = datetime.now(UTC)

    if not is_quiz_available_at(quiz.available_from, quiz.available_until, now):
        raise ConflictError("Тест недоступен вне окна доступности.", code="quiz_not_available")

    questions: list[QuizQuestion] = await list_quiz_questions(session, quiz.id)

    if not questions:
        raise ConflictError("В тесте нет вопросов.", code="quiz_has_no_questions")

    attempts: list[QuizAttempt] = await expire_stale_attempts(session, quiz.id, actor.id, now)
    active_attempt: QuizAttempt | None = next(
        (item for item in attempts if item.status == QuizAttemptStatus.IN_PROGRESS.value),
        None,
    )

    if active_attempt is not None:
        await session.commit()
        await session.refresh(active_attempt)

        return build_attempt_start_response(active_attempt, questions, shuffle=quiz.shuffle_questions)

    if len(attempts) >= quiz.max_attempts:
        await session.commit()
        raise ConflictError("Лимит попыток прохождения теста исчерпан.", code="attempt_limit_reached")

    next_number: int = max((item.attempt_number for item in attempts), default=0) + 1
    expires_at: datetime = compute_attempt_expires_at(
        now,
        quiz.time_limit_minutes,
        quiz.available_until,
        QUIZ_DEFAULT_ATTEMPT_TTL_HOURS,
    )

    if expires_at <= now:
        raise ConflictError("Окно доступности теста уже закрыто.", code="quiz_not_available")

    attempt: QuizAttempt = QuizAttempt(
        quiz_id=quiz.id,
        student_id=actor.id,
        attempt_number=next_number,
        status=QuizAttemptStatus.IN_PROGRESS.value,
        started_at=now,
        expires_at=expires_at,
        answers={},
    )
    session.add(attempt)
    await session.commit()
    await session.refresh(attempt)

    return build_attempt_start_response(attempt, questions, shuffle=quiz.shuffle_questions)


async def submit_quiz_attempt(
    session: AsyncSession,
    actor: User,
    attempt_id: UUID,
    payload: QuizAttemptSubmitRequest,
) -> QuizAttemptResultResponse:
    """
    Завершает попытку теста и автоматически проверяет ответы.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Студент-владелец попытки.
        attempt_id: UUID попытки.
        payload: Ответы студента по UUID вопросов.

    Returns:
        QuizAttemptResultResponse: Результат попытки без правильных ответов.

    Raises:
        NotFoundError: Если попытка не найдена или принадлежит другому студенту.
        ConflictError: Если попытка уже завершена (`attempt_already_completed`)
            или истекла (`attempt_expired`).

    Notes:
        `multiple_choice` засчитывается только при полном совпадении набора;
        `short_text` сравнивается без учёта регистра и крайних пробелов;
        процент округляется до целого, прохождение — по `passing_score` теста.

    Examples:
        >>> result = await submit_quiz_attempt(session, actor, attempt_id, payload)
    """
    attempt: QuizAttempt = await get_quiz_attempt_or_404(session, attempt_id)

    if attempt.student_id != actor.id:
        raise NotFoundError()

    quiz: Quiz = await get_quiz_or_404(session, attempt.quiz_id)

    if attempt.status == QuizAttemptStatus.COMPLETED.value:
        raise ConflictError("Попытка уже завершена.", code="attempt_already_completed")

    now: datetime = datetime.now(UTC)

    if attempt.status == QuizAttemptStatus.EXPIRED.value or normalize_learn_utc(attempt.expires_at) <= now:
        attempt.status = QuizAttemptStatus.EXPIRED.value
        await session.commit()
        raise ConflictError("Время попытки истекло.", code="attempt_expired")

    questions: list[QuizQuestion] = await list_quiz_questions(session, quiz.id)
    answers: dict[str, Any] = dict(payload.answers)
    _earned, _total, percent = evaluate_quiz_answers(questions, answers)
    attempt.answers = answers
    attempt.status = QuizAttemptStatus.COMPLETED.value
    attempt.completed_at = now
    attempt.score_percent = percent
    attempt.passed = percent >= quiz.passing_score
    await session.commit()
    await session.refresh(attempt)

    return QuizAttemptResultResponse.model_validate(attempt)


__all__ = [
    "add_quiz_question",
    "apply_quiz_update_fields",
    "build_attempt_start_response",
    "build_student_questions",
    "count_quiz_questions",
    "create_quiz",
    "expire_stale_attempts",
    "get_quiz_attempt_or_404",
    "get_quiz_detail",
    "get_quiz_or_404",
    "list_group_quizzes",
    "list_quiz_questions",
    "start_quiz_attempt",
    "submit_quiz_attempt",
    "update_quiz",
    "validate_quiz_window",
]
