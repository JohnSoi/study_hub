"""
Перечисления модуля learning.
"""

from enum import StrEnum


class MaterialType(StrEnum):
    """
    Тип учебного материала.

    Notes:
        `file` требует ключ хранения файла; `text` и `link` — содержимое.

    Examples:
        >>> MaterialType.LINK.value
        'link'
    """

    TEXT = "text"
    LINK = "link"
    FILE = "file"


class SubmissionStatus(StrEnum):
    """
    Статус сдачи задания студентом.

    Notes:
        Повторная сдача до оценивания перезаписывает прежнюю; после оценки запрещена.

    Examples:
        >>> SubmissionStatus.GRADED.value
        'graded'
    """

    SUBMITTED = "submitted"
    GRADED = "graded"


class QuizStatus(StrEnum):
    """
    Статус теста.

    Notes:
        Только `published` тест доступен студентам в окне доступности.

    Examples:
        >>> QuizStatus.DRAFT.value
        'draft'
    """

    DRAFT = "draft"
    PUBLISHED = "published"
    ARCHIVED = "archived"


class QuestionType(StrEnum):
    """
    Тип вопроса теста.

    Notes:
        Частичный балл за `multiple_choice` не начисляется.

    Examples:
        >>> QuestionType.SHORT_TEXT.value
        'short_text'
    """

    SINGLE_CHOICE = "single_choice"
    MULTIPLE_CHOICE = "multiple_choice"
    SHORT_TEXT = "short_text"


class QuizAttemptStatus(StrEnum):
    """
    Статус попытки прохождения теста.

    Notes:
        Таймер ограничивается сервером через `expires_at`.

    Examples:
        >>> QuizAttemptStatus.IN_PROGRESS.value
        'in_progress'
    """

    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    EXPIRED = "expired"
