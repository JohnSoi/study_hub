"""
Сервисы модулей курса и учебных материалов модуля learning.
"""

from typing import Any
from uuid import UUID

from fastapi import UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import (
    ConflictError,
    CreatedVia,
    NotFoundError,
    UnprocessableError,
    build_file_response_headers,
    settings,
    validate_url,
)
from app.modules.catalog import ensure_course_writer, get_course_or_404
from app.modules.groups import Group, get_group_or_404
from app.modules.identity import User

from .access import (
    ensure_learning_group_reader,
    ensure_learning_group_writer,
    validate_course_module,
    validate_plan_item_for_course,
)
from .consts import (
    MATERIAL_DOWNLOAD_FALLBACK_NAME,
    MATERIAL_FILE_TYPE,
    MATERIAL_JSON_TYPES,
    MATERIAL_LINK_TYPE,
)
from .models import CourseModule, Material
from .schemas import CourseModuleCreateRequest, CourseModuleResponse, MaterialCreateRequest, MaterialResponse
from .utils import delete_stored_file_best_effort, read_stored_bytes, read_upload_bytes, store_uploaded_bytes


async def list_course_modules(session: AsyncSession, course_id: UUID) -> list[CourseModuleResponse]:
    """
    Возвращает модули курса в порядке позиций.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        course_id: UUID курса.

    Returns:
        list[CourseModuleResponse]: Модули курса.

    Raises:
        NotFoundError: Если курс не существует.

    Notes:
        Используется формой привязки материалов к модулю.

    Examples:
        >>> modules = await list_course_modules(session, course_id)
    """
    await get_course_or_404(session, course_id)
    statement: Any = select(CourseModule).where(CourseModule.course_id == course_id).order_by(CourseModule.position)
    result: Any = await session.execute(statement)

    return [CourseModuleResponse.model_validate(item) for item in result.scalars().all()]


async def create_course_module(
    session: AsyncSession,
    actor: User,
    course_id: UUID,
    payload: CourseModuleCreateRequest,
) -> CourseModuleResponse:
    """
    Создаёт модуль курса с необязательной позицией.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Пользователь с правом изменения курса.
        course_id: UUID курса.
        payload: Название, описание и необязательная позиция.

    Returns:
        CourseModuleResponse: Созданный модуль.

    Raises:
        NotFoundError: Если курс не существует.
        ForbiddenError: Если пользователь не может изменять курс.
        ConflictError: Если указанная позиция уже занята.

    Notes:
        Без позиции модуль добавляется в конец списка.

    Examples:
        >>> module = await create_course_module(session, actor, course_id, payload)
    """
    course = await get_course_or_404(session, course_id)
    ensure_course_writer(actor, course)
    title: str = payload.title.strip()

    if not title:
        raise UnprocessableError("Название модуля не может быть пустым.", code="invalid_module_title")

    existing_stmt: Any = select(CourseModule).where(CourseModule.course_id == course_id)
    existing_result: Any = await session.execute(existing_stmt)
    existing: list[CourseModule] = list(existing_result.scalars().all())
    position: int

    if payload.position is None:
        position = max((item.position for item in existing), default=0) + 1
    else:
        position = payload.position

        if any(item.position == position for item in existing):
            raise ConflictError("Позиция модуля уже занята.", code="module_position_taken")

    module: CourseModule = CourseModule(
        course_id=course_id,
        title=title,
        description=payload.description.strip() if payload.description is not None else None,
        position=position,
    )
    session.add(module)
    await session.commit()
    await session.refresh(module)

    return CourseModuleResponse.model_validate(module)


async def list_group_materials(
    session: AsyncSession,
    actor: User,
    group_id: UUID,
) -> list[MaterialResponse]:
    """
    Возвращает материалы группы, доступные пользователю.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный сотрудник или студент группы.
        group_id: UUID группы.

    Returns:
        list[MaterialResponse]: Материалы группы в порядке создания.

    Raises:
        NotFoundError: Если группа недоступна пользователю.
        ForbiddenError: Если роль не имеет доступа к материалам.

    Notes:
        Родители и посторонние студенты получают отказ.

    Examples:
        >>> materials = await list_group_materials(session, actor, group_id)
    """
    group: Group = await ensure_learning_group_reader(session, actor, group_id)
    statement: Any = select(Material).where(Material.group_id == group.id).order_by(Material.created_at)
    result: Any = await session.execute(statement)

    return [MaterialResponse.model_validate(item) for item in result.scalars().all()]


async def create_material(
    session: AsyncSession,
    actor: User,
    group_id: UUID,
    payload: MaterialCreateRequest,
) -> MaterialResponse:
    """
    Создаёт текстовый или ссылочный учебный материал группы.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Преподаватель группы или управляющий сотрудник.
        group_id: UUID группы.
        payload: Тип, название, содержимое и привязки материала.

    Returns:
        MaterialResponse: Созданный материал.

    Raises:
        NotFoundError: Если группа, модуль или тема плана не найдены.
        ForbiddenError: Если нет прав на добавление материалов.
        UnprocessableError: Если для типа `file` использован JSON-эндпоинт,
            содержимое пустое, URL невалиден или привязка чужая курсу.

    Notes:
        Для `link` содержимое проверяется валидатором URL; для `text` —
        сохраняется как текст.

    Examples:
        >>> material = await create_material(session, actor, group_id, payload)
    """
    group: Group = await ensure_learning_group_writer(session, actor, group_id)
    material_type: str = payload.type.value

    if material_type not in MATERIAL_JSON_TYPES:
        raise UnprocessableError(
            "Файловый материал создаётся через загрузку файла.",
            code="material_type_requires_upload",
        )

    title: str = payload.title.strip()
    content: str = payload.content.strip()

    if not title:
        raise UnprocessableError("Название материала не может быть пустым.", code="invalid_material_title")

    if not content:
        raise UnprocessableError("Содержимое материала не может быть пустым.", code="invalid_material_content")

    if material_type == MATERIAL_LINK_TYPE:
        content = validate_url(content)

    await validate_course_module(session, payload.module_id, group.course_id)
    await validate_plan_item_for_course(session, payload.plan_item_id, group.course_id)
    material: Material = Material(
        group_id=group.id,
        module_id=payload.module_id,
        plan_item_id=payload.plan_item_id,
        type=material_type,
        title=title,
        content=content,
        created_by=actor.id,
        created_via=CreatedVia.WEB.value,
    )
    session.add(material)
    await session.commit()
    await session.refresh(material)

    return MaterialResponse.model_validate(material)


async def upload_material_file(
    session: AsyncSession,
    actor: User,
    group_id: UUID,
    *,
    title: str,
    upload: UploadFile,
    module_id: UUID | None = None,
    plan_item_id: UUID | None = None,
) -> MaterialResponse:
    """
    Загружает файловый учебный материал группы.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Преподаватель группы или управляющий сотрудник.
        group_id: UUID группы.
        title: Название материала.
        upload: Загруженный файл.
        module_id: Необязательный UUID модуля курса.
        plan_item_id: Необязательный UUID темы плана.

    Returns:
        MaterialResponse: Созданный файловый материал.

    Raises:
        NotFoundError: Если группа, модуль или тема плана не найдены.
        ForbiddenError: Если нет прав на добавление материалов.
        FileTooLargeError: Если файл превышает `MATERIAL_MAX_FILE_SIZE_MB`.
        UnsupportedFileTypeError: Если MIME/расширение не разрешены.
        UnprocessableError: Если название пустое, файл пуст или привязка чужая курсу.

    Notes:
        Файл сохраняется под случайным ключом; исходное имя и MIME-тип фиксируются
        в БД. При ошибке сохранения в БД файл удаляется best-effort.

    Examples:
        >>> material = await upload_material_file(session, actor, group_id, title="Лекция", upload=file)
    """
    group: Group = await ensure_learning_group_writer(session, actor, group_id)
    cleaned_title: str = title.strip()

    if not cleaned_title:
        raise UnprocessableError("Название материала не может быть пустым.", code="invalid_material_title")

    await validate_course_module(session, module_id, group.course_id)
    await validate_plan_item_for_course(session, plan_item_id, group.course_id)
    data: bytes = await read_upload_bytes(upload, max_size_mb=settings.material_max_file_size_mb)
    storage_key: str
    validated: Any
    storage_key, validated = await store_uploaded_bytes(
        data,
        max_size_mb=settings.material_max_file_size_mb,
        filename=upload.filename or MATERIAL_DOWNLOAD_FALLBACK_NAME,
        mime_type=upload.content_type,
    )
    material: Material = Material(
        group_id=group.id,
        module_id=module_id,
        plan_item_id=plan_item_id,
        type=MATERIAL_FILE_TYPE,
        title=cleaned_title,
        content=None,
        file_key=storage_key,
        original_filename=validated.sanitized_filename,
        mime_type=validated.mime_type,
        size_bytes=validated.size_bytes,
        created_by=actor.id,
        created_via=CreatedVia.WEB.value,
    )

    try:
        session.add(material)
        await session.commit()
        await session.refresh(material)
    except Exception:
        await delete_stored_file_best_effort(storage_key)
        raise

    return MaterialResponse.model_validate(material)


async def get_material_or_404(session: AsyncSession, material_id: UUID) -> Material:
    """
    Возвращает материал по UUID или выбрасывает `404`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        material_id: UUID материала.

    Returns:
        Material: Найденный материал.

    Raises:
        NotFoundError: Если материал не существует.

    Notes:
        Используется скачиванием файла материала.

    Examples:
        >>> material = await get_material_or_404(session, material_id)
    """
    statement: Any = select(Material).where(Material.id == material_id)
    result: Any = await session.execute(statement)
    material: Material | None = result.scalar_one_or_none()

    if material is None:
        raise NotFoundError()

    return material


async def download_material_file(
    session: AsyncSession,
    actor: User,
    material_id: UUID,
) -> tuple[bytes, dict[str, str], str]:
    """
    Возвращает содержимое и заголовки скачивания файлового материала.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный сотрудник или активный студент группы.
        material_id: UUID материала.

    Returns:
        tuple[bytes, dict[str, str], str]: Байты файла, безопасные заголовки ответа
        и MIME-тип.

    Raises:
        NotFoundError: Если материал не найден, не является файлом или группа
            недоступна пользователю.
        ForbiddenError: Если роль не имеет доступа к материалам.

    Notes:
        Файл отдаётся только авторизованным участникам группы; родители
        доступа не получают.

    Examples:
        >>> data, headers, media_type = await download_material_file(session, actor, material_id)
    """
    material: Material = await get_material_or_404(session, material_id)
    group: Group = await get_group_or_404(session, material.group_id)
    await ensure_learning_group_reader(session, actor, group.id)

    if material.type != MATERIAL_FILE_TYPE or not material.file_key:
        raise NotFoundError()

    data: bytes = await read_stored_bytes(material.file_key)
    filename: str = material.original_filename or MATERIAL_DOWNLOAD_FALLBACK_NAME
    mime_type: str = material.mime_type or "application/octet-stream"
    headers: dict[str, str] = build_file_response_headers(filename, mime_type)

    return data, headers, mime_type


__all__ = [
    "create_course_module",
    "create_material",
    "download_material_file",
    "get_material_or_404",
    "list_course_modules",
    "list_group_materials",
    "upload_material_file",
]
