"""
Схемы данных модуля feedback: отзывы, оценки преподавателей и модерация.
"""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from .consts import MAX_RATING_COMMENT_LENGTH, MAX_REVIEW_TEXT_LENGTH
from .types import ModerationDecision, ModerationStatus


class ReviewCreateRequest(BaseModel):
    """
    Тело запроса отзыва студента о курсе.

    Attributes:
        rating: Оценка курса от 1 до 5.
        text: Текст отзыва.

    Notes:
        Отзыв создаётся в статусе `pending` и публикуется только после
        одобрения модератором.

    Examples:
        >>> ReviewCreateRequest(rating=5, text="Отличный курс")
    """

    model_config = ConfigDict(extra="forbid")

    rating: int = Field(ge=1, le=5)
    text: str = Field(min_length=1, max_length=MAX_REVIEW_TEXT_LENGTH)


class ReviewResponse(BaseModel):
    """
    Представление отзыва о курсе.

    Attributes:
        id: UUID отзыва.
        course_id: UUID курса.
        author_user_id: UUID автора или `null` для обезличенного отзыва.
        author_name: Отображаемое имя автора.
        rating: Оценка курса 1–5.
        text: Текст отзыва.
        status: Статус модерации (`pending`/`approved`/`rejected`).
        is_public: Признак публикации (только при `approved`).
        moderated_by: UUID модератора.
        moderated_at: Время решения модератора (UTC).
        moderation_reason: Причина решения модератора.
        created_at: Время создания отзыва (UTC).
        updated_at: Время последнего изменения отзыва (UTC).

    Notes:
        `is_public` не может быть истинным без статуса `approved`.

    Examples:
        >>> ReviewResponse.model_validate(review)
    """

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    course_id: UUID
    author_user_id: UUID | None
    author_name: str
    rating: int
    text: str
    status: ModerationStatus
    is_public: bool
    moderated_by: UUID | None
    moderated_at: datetime | None
    moderation_reason: str | None
    created_at: datetime
    updated_at: datetime


class ModerationDecisionRequest(BaseModel):
    """
    Тело решения модератора по отзыву или комментарию оценки.

    Attributes:
        decision: Решение `approve` или `reject`.
        reason: Причина решения; обязательна при отклонении.

    Notes:
        Каждое решение фиксируется в аудите без текста и имени автора.

    Examples:
        >>> ModerationDecisionRequest(decision="reject", reason="Спам")
    """

    model_config = ConfigDict(extra="forbid")

    decision: ModerationDecision
    reason: str | None = Field(default=None, max_length=1000)


class TeacherRatingUpsertRequest(BaseModel):
    """
    Тело запроса создания или изменения оценки преподавателя студентом.

    Attributes:
        rating: Оценка преподавателя от 1 до 5.
        comment: Необязательный текстовый комментарий.

    Notes:
        Одна актуальная оценка на пару «студент — преподаватель»; при изменении
        комментария он повторно отправляется на модерацию.

    Examples:
        >>> TeacherRatingUpsertRequest(rating=5, comment="Отличный преподаватель")
    """

    model_config = ConfigDict(extra="forbid")

    rating: int = Field(ge=1, le=5)
    comment: str | None = Field(default=None, max_length=MAX_RATING_COMMENT_LENGTH)


class TeacherRatingResponse(BaseModel):
    """
    Представление оценки преподавателя студентом.

    Attributes:
        id: UUID оценки.
        teacher_id: UUID преподавателя.
        student_id: UUID студента-автора.
        rating: Оценка преподавателя 1–5.
        comment: Текст комментария или `null`.
        comment_status: Статус модерации комментария или `null`.
        comment_is_public: Признак публикации комментария.
        moderated_by: UUID модератора.
        moderated_at: Время решения модератора (UTC).
        moderation_reason: Причина решения модератора.
        created_at: Время создания оценки (UTC).
        updated_at: Время последнего изменения оценки (UTC).

    Notes:
        Числовая оценка учитывается сразу, независимо от модерации комментария.

    Examples:
        >>> TeacherRatingResponse.model_validate(rating)
    """

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    teacher_id: UUID
    student_id: UUID
    rating: int
    comment: str | None
    comment_status: ModerationStatus | None
    comment_is_public: bool
    moderated_by: UUID | None
    moderated_at: datetime | None
    moderation_reason: str | None
    created_at: datetime
    updated_at: datetime


class TeacherRatingSummaryResponse(BaseModel):
    """
    Сводка оценок преподавателя с учётом роли смотрящего.

    Attributes:
        teacher_id: UUID преподавателя.
        ratings_count: Общее количество оценок.
        average_rating: Средняя оценка или `null`, если оценок нет.
        public_average_rating: Публичная средняя или `null` до порога
            `TEACHER_RATING_MIN_COUNT`.
        enough_ratings: Признак достаточности оценок для публичной средней.
        min_ratings_count: Порог количества оценок для публичной средней.
        approved_comments: Одобренные публичные комментарии без имён авторов.
        ratings: Полные оценки с авторами (только для админа, директора и
            завуча своих групп); иначе пустой список.

    Notes:
        Преподаватель и студенты не видят авторов чужих оценок; преподаватель
        видит только агрегаты и одобренные комментарии.

    Examples:
        >>> TeacherRatingSummaryResponse(...)
    """

    teacher_id: UUID
    ratings_count: int
    average_rating: float | None
    public_average_rating: float | None
    enough_ratings: bool
    min_ratings_count: int
    approved_comments: list[str]
    ratings: list[TeacherRatingResponse]


class ModerationQueueReview(BaseModel):
    """
    Отзыв о курсе в очереди модерации.

    Attributes:
        id: UUID отзыва.
        course_id: UUID курса.
        author_user_id: UUID автора или `null`.
        author_name: Отображаемое имя автора.
        rating: Оценка курса 1–5.
        text: Текст отзыва.
        status: Статус модерации.
        created_at: Время создания отзыва (UTC).

    Notes:
        Используется очередью модерации для менеджера, директора и админа.

    Examples:
        >>> ModerationQueueReview(...)
    """

    id: UUID
    course_id: UUID
    author_user_id: UUID | None
    author_name: str
    rating: int
    text: str
    status: ModerationStatus
    created_at: datetime


class ModerationQueueTeacherRating(BaseModel):
    """
    Комментарий к оценке преподавателя в очереди модерации.

    Attributes:
        id: UUID оценки.
        teacher_id: UUID преподавателя.
        student_id: UUID студента-автора.
        rating: Оценка преподавателя 1–5.
        comment: Текст комментария.
        comment_status: Статус модерации комментария.
        created_at: Время создания оценки (UTC).

    Notes:
        В очередь попадают только комментарии в статусе `pending`.

    Examples:
        >>> ModerationQueueTeacherRating(...)
    """

    id: UUID
    teacher_id: UUID
    student_id: UUID
    rating: int
    comment: str | None
    comment_status: ModerationStatus | None
    created_at: datetime


class ModerationQueueResponse(BaseModel):
    """
    Очередь модерации: отзывы о курсах и комментарии к оценкам преподавателей.

    Attributes:
        reviews: Ожидающие отзывы о курсах.
        teacher_ratings: Ожидающие комментарии к оценкам преподавателей.

    Notes:
        Состав очереди ограничен видимыми филиалами модератора.

    Examples:
        >>> ModerationQueueResponse(reviews=[], teacher_ratings=[])
    """

    reviews: list[ModerationQueueReview]
    teacher_ratings: list[ModerationQueueTeacherRating]


__all__ = [
    "ModerationDecisionRequest",
    "ModerationQueueResponse",
    "ModerationQueueReview",
    "ModerationQueueTeacherRating",
    "ReviewCreateRequest",
    "ReviewResponse",
    "TeacherRatingResponse",
    "TeacherRatingSummaryResponse",
    "TeacherRatingUpsertRequest",
]
