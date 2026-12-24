"""
Перечисления модуля crm.
"""

from enum import StrEnum


class LeadSource(StrEnum):
    """
    Источник заявки (лида).

    Notes:
        Заявка с публичного сайта имеет источник `site`.

    Examples:
        >>> LeadSource.SITE.value
        'site'
    """

    SITE = "site"
    MANAGER = "manager"
    REFERRAL = "referral"
    OTHER = "other"


class LeadStatus(StrEnum):
    """
    Статус лида в воронке продаж.

    Notes:
        При переходе в `accepted` создаются студент, зачисление и счёт.

    Examples:
        >>> LeadStatus.ACCEPTED.value
        'accepted'
    """

    NEW = "new"
    CONTACTED = "contacted"
    TRIAL = "trial"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    LOST = "lost"
