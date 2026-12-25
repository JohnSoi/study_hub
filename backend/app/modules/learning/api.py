"""
HTTP-эндпоинты модуля learning: материалы, задания, сдачи и тесты.
"""

from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, Request, Response, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import require_auth
from app.core import RateLimitScope, enforce_rate_limit, get_db_session, settings
from app.modules.identity import User

from .assignment_services import (
    create_assignment,
    download_submission_file,
    get_own_submission,
    grade_submission,
    list_assignment_submissions,
    list_group_assignments,
    submit_assignment,
)
from .consts import (
    LEARNING_GRADE_ROLES,
    LEARNING_READ_ROLES,
    LEARNING_SUBMISSION_ROLES,
    LEARNING_WRITE_ROLES,
)
from .material_services import (
    create_course_module,
    create_material,
    download_material_file,
    list_course_modules,
    list_group_materials,
    upload_material_file,
)
from .quiz_services import (
    add_quiz_question,
    create_quiz,
    get_quiz_detail,
    list_group_quizzes,
    start_quiz_attempt,
    submit_quiz_attempt,
    update_quiz,
)
from .schemas import (
    AssignmentCreateRequest,
    AssignmentResponse,
    CourseModuleCreateRequest,
    CourseModuleResponse,
    MaterialCreateRequest,
    MaterialResponse,
    QuizAttemptResultResponse,
    QuizAttemptStartResponse,
    QuizAttemptSubmitRequest,
    QuizCreateRequest,
    QuizDetailResponse,
    QuizQuestionInput,
    QuizQuestionResponse,
    QuizResponse,
    QuizUpdateRequest,
    SubmissionGradeRequest,
    SubmissionResponse,
)

router: APIRouter = APIRouter(tags=["learning"])


async def _apply_upload_rate_limit(request: Request, response: Response, actor: User) -> None:
    """Применяет лимит `rl:upload:{user_id}` к загрузке файлов."""
    await enforce_rate_limit(
        request,
        response,
        RateLimitScope.UPLOAD,
        str(actor.id),
        limit=settings.upload_rate_limit,
        window_seconds=settings.upload_rate_window_seconds,
    )


@router.get(
    "/courses/{course_id}/modules",
    response_model=list[CourseModuleResponse],
    summary="Модули курса",
)
async def get_course_modules(
    course_id: UUID,
    _current_user: User = Depends(require_auth("learning:read", roles=LEARNING_READ_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> list[CourseModuleResponse]:
    """
    Возвращает модули курса в порядке позиций.

    Args:
        course_id: UUID курса.
        _current_user: Аутентифицированный пользователь.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[CourseModuleResponse]: Модули курса.

    Raises:
        NotFoundError: Если курс не существует.

    Notes:
        Используется формой привязки материалов к модулю.

    Examples:
        >>> response = client.get(f"/api/v1/courses/{course_id}/modules", headers=headers)
    """
    return await list_course_modules(session, course_id)


@router.post(
    "/courses/{course_id}/modules",
    response_model=CourseModuleResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создание модуля курса",
)
async def post_course_module(
    course_id: UUID,
    payload: CourseModuleCreateRequest,
    current_user: User = Depends(require_auth("learning:write", roles=LEARNING_WRITE_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> CourseModuleResponse:
    """
    Создаёт модуль курса.

    Args:
        course_id: UUID курса.
        payload: Название, описание и необязательная позиция.
        current_user: Пользователь с правом изменения курса.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        CourseModuleResponse: Созданный модуль.

    Raises:
        NotFoundError: Если курс не существует.
        ForbiddenError: Если пользователь не может изменять курс.
        ConflictError: Если позиция модуля уже занята.

    Notes:
        Без позиции модуль добавляется в конец списка.

    Examples:
        >>> response = client.post(f"/api/v1/courses/{course_id}/modules", json={...}, headers=headers)
    """
    return await create_course_module(session, current_user, course_id, payload)


@router.get(
    "/groups/{group_id}/materials",
    response_model=list[MaterialResponse],
    summary="Материалы группы",
)
async def get_group_materials(
    group_id: UUID,
    current_user: User = Depends(require_auth("learning:read", roles=LEARNING_READ_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> list[MaterialResponse]:
    """
    Возвращает материалы группы, доступные пользователю.

    Args:
        group_id: UUID группы.
        current_user: Сотрудник или активный студент группы.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[MaterialResponse]: Материалы группы в порядке создания.

    Raises:
        NotFoundError: Если группа недоступна пользователю.
        ForbiddenError: Если роль не имеет доступа к материалам.

    Notes:
        Родители и посторонние студенты получают отказ.

    Examples:
        >>> response = client.get(f"/api/v1/groups/{group_id}/materials", headers=headers)
    """
    return await list_group_materials(session, current_user, group_id)


@router.post(
    "/groups/{group_id}/materials",
    response_model=MaterialResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создание текстового или ссылочного материала",
)
async def post_group_material(
    group_id: UUID,
    payload: MaterialCreateRequest,
    current_user: User = Depends(require_auth("learning:write", roles=LEARNING_WRITE_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> MaterialResponse:
    """
    Создаёт текстовый или ссылочный материал группы.

    Args:
        group_id: UUID группы.
        payload: Тип, название, содержимое и привязки материала.
        current_user: Преподаватель группы или управляющий сотрудник.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        MaterialResponse: Созданный материал.

    Raises:
        NotFoundError: Если группа, модуль или тема плана не найдены.
        ForbiddenError: Если нет прав на добавление материалов.
        UnprocessableError: Если для типа `file` использован JSON-эндпоинт
            или URL/привязка некорректны.

    Notes:
        Файлы загружаются через `POST /groups/{id}/materials/upload`.

    Examples:
        >>> response = client.post(
        ...     f"/api/v1/groups/{group_id}/materials",
        ...     json={"type": "link", "title": "Статья", "content": "https://example.com"},
        ...     headers=headers,
        ... )
    """
    return await create_material(session, current_user, group_id, payload)


@router.post(
    "/groups/{group_id}/materials/upload",
    response_model=MaterialResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Загрузка файлового материала",
)
async def post_group_material_upload(
    request: Request,
    response: Response,
    group_id: UUID,
    title: str = Form(min_length=1, max_length=200),
    file: UploadFile = File(...),
    module_id: UUID | None = Form(default=None),
    plan_item_id: UUID | None = Form(default=None),
    current_user: User = Depends(require_auth("learning:write", roles=LEARNING_WRITE_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> MaterialResponse:
    """
    Загружает файловый учебный материал группы.

    Args:
        request: Текущий HTTP-запрос для rate limiting.
        response: Объект ответа для заголовков `X-RateLimit-*`.
        group_id: UUID группы.
        title: Название материала.
        file: Загруженный файл.
        module_id: Необязательный UUID модуля курса.
        plan_item_id: Необязательный UUID темы плана.
        current_user: Преподаватель группы или управляющий сотрудник.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        MaterialResponse: Созданный файловый материал.

    Raises:
        RateLimitError: При превышении лимита `rl:upload:{user_id}`.
        NotFoundError: Если группа, модуль или тема плана не найдены.
        ForbiddenError: Если нет прав на добавление материалов.
        FileTooLargeError: Если файл превышает `MATERIAL_MAX_FILE_SIZE_MB`.
        UnsupportedFileTypeError: Если MIME/расширение не разрешены.

    Notes:
        Файл сохраняется под случайным ключом; исходное имя и MIME-тип
        фиксируются в БД.

    Examples:
        >>> response = client.post(
        ...     f"/api/v1/groups/{group_id}/materials/upload",
        ...     data={"title": "Лекция"},
        ...     files={"file": ("doc.pdf", b"%PDF-1.4", "application/pdf")},
        ...     headers=headers,
        ... )
    """
    await _apply_upload_rate_limit(request, response, current_user)

    return await upload_material_file(
        session,
        current_user,
        group_id,
        title=title,
        upload=file,
        module_id=module_id,
        plan_item_id=plan_item_id,
    )


@router.get("/materials/{material_id}/download", summary="Скачивание файла материала")
async def get_material_download(
    material_id: UUID,
    current_user: User = Depends(require_auth("learning:read", roles=LEARNING_READ_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> Response:
    """
    Отдаёт файл учебного материала авторизованному участнику группы.

    Args:
        material_id: UUID материала.
        current_user: Сотрудник или активный студент группы.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        Response: Файл с `Content-Disposition: attachment` и `nosniff`.

    Raises:
        NotFoundError: Если материал не найден, не является файлом или группа
            недоступна пользователю.
        ForbiddenError: Если роль не имеет доступа к материалам.

    Notes:
        Публичной статики нет: без авторизации эндпоинт возвращает `401`.

    Examples:
        >>> response = client.get(f"/api/v1/materials/{material_id}/download", headers=headers)
    """
    data, headers, media_type = await download_material_file(session, current_user, material_id)

    return Response(content=data, media_type=media_type, headers=headers)


@router.get(
    "/groups/{group_id}/assignments",
    response_model=list[AssignmentResponse],
    summary="Задания группы",
)
async def get_group_assignments(
    group_id: UUID,
    current_user: User = Depends(require_auth("learning:read", roles=LEARNING_READ_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> list[AssignmentResponse]:
    """
    Возвращает задания группы, доступные пользователю.

    Args:
        group_id: UUID группы.
        current_user: Сотрудник или активный студент группы.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[AssignmentResponse]: Задания группы по сроку сдачи.

    Raises:
        NotFoundError: Если группа недоступна пользователю.
        ForbiddenError: Если роль не имеет доступа к заданиям.

    Notes:
        Родители и посторонние студенты получают отказ.

    Examples:
        >>> response = client.get(f"/api/v1/groups/{group_id}/assignments", headers=headers)
    """
    return await list_group_assignments(session, current_user, group_id)


@router.post(
    "/groups/{group_id}/assignments",
    response_model=AssignmentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создание задания группы",
)
async def post_group_assignment(
    group_id: UUID,
    payload: AssignmentCreateRequest,
    current_user: User = Depends(require_auth("learning:write", roles=LEARNING_WRITE_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> AssignmentResponse:
    """
    Создаёт задание группы.

    Args:
        group_id: UUID группы.
        payload: Параметры задания.
        current_user: Преподаватель группы или управляющий сотрудник.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        AssignmentResponse: Созданное задание.

    Raises:
        NotFoundError: Если группа или тема плана не найдены.
        ForbiddenError: Если нет прав на создание задания.
        UnprocessableError: Если название пустое или тема плана чужая курсу.

    Notes:
        Для темы плана проверяется принадлежность курсу группы.

    Examples:
        >>> response = client.post(f"/api/v1/groups/{group_id}/assignments", json={...}, headers=headers)
    """
    return await create_assignment(session, current_user, group_id, payload)


@router.post(
    "/assignments/{assignment_id}/submission",
    response_model=SubmissionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Сдача задания студентом",
)
async def post_assignment_submission(
    request: Request,
    response: Response,
    assignment_id: UUID,
    text_answer: str | None = Form(default=None),
    file: UploadFile | None = File(default=None),
    current_user: User = Depends(require_auth("learning:write", roles=LEARNING_SUBMISSION_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> SubmissionResponse:
    """
    Создаёт или перезаписывает сдачу задания студентом.

    Args:
        request: Текущий HTTP-запрос для rate limiting.
        response: Объект ответа для заголовков `X-RateLimit-*`.
        assignment_id: UUID задания.
        text_answer: Необязательный текстовый ответ.
        file: Необязательный файл сдачи.
        current_user: Активный студент группы задания.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        SubmissionResponse: Созданная или обновлённая сдача.

    Raises:
        RateLimitError: При превышении лимита `rl:upload:{user_id}` (для файла).
        NotFoundError: Если задание не найдено или студент не зачислен в группу.
        ConflictError: Если срок истёк без `allow_late` (`deadline_passed`)
            или сдача уже оценена (`already_graded`).
        UnprocessableError: Если не передан ни текст, ни файл.

    Notes:
        Повторная сдача до оценки перезаписывает содержимое; после оценки
        возвращается `409 already_graded`.

    Examples:
        >>> response = client.post(
        ...     f"/api/v1/assignments/{assignment_id}/submission",
        ...     data={"text_answer": "Мой ответ"},
        ...     headers=student_headers,
        ... )
    """

    if file is not None:
        await _apply_upload_rate_limit(request, response, current_user)

    return await submit_assignment(
        session,
        current_user,
        assignment_id,
        text_answer=text_answer,
        upload=file,
    )


@router.get(
    "/assignments/{assignment_id}/submissions",
    response_model=list[SubmissionResponse],
    summary="Сдачи задания",
)
async def get_assignment_submissions(
    assignment_id: UUID,
    current_user: User = Depends(require_auth("learning:read", roles=LEARNING_WRITE_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> list[SubmissionResponse]:
    """
    Возвращает сдачи задания для преподавателя или управляющего сотрудника.

    Args:
        assignment_id: UUID задания.
        current_user: Преподаватель группы или управляющий сотрудник.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[SubmissionResponse]: Сдачи в порядке отправки.

    Raises:
        NotFoundError: Если задание не найдено или группа не видима.
        ForbiddenError: Если нет прав на просмотр сдач группы.

    Notes:
        Студенты и родители чужие сдачи не видят.

    Examples:
        >>> response = client.get(f"/api/v1/assignments/{assignment_id}/submissions", headers=headers)
    """
    return await list_assignment_submissions(session, current_user, assignment_id)


@router.get(
    "/assignments/{assignment_id}/submission",
    response_model=SubmissionResponse,
    summary="Своя сдача задания",
)
async def get_my_assignment_submission(
    assignment_id: UUID,
    current_user: User = Depends(require_auth("learning:read", roles=LEARNING_SUBMISSION_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> SubmissionResponse:
    """
    Возвращает собственную сдачу студента по заданию.

    Args:
        assignment_id: UUID задания.
        current_user: Активный студент группы задания.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        SubmissionResponse: Собственная сдача студента.

    Raises:
        NotFoundError: Если задание не найдено, студент не в группе или сдачи нет.

    Notes:
        Используется студентом для просмотра статуса и оценки.

    Examples:
        >>> response = client.get(f"/api/v1/assignments/{assignment_id}/submission", headers=student_headers)
    """
    return await get_own_submission(session, current_user, assignment_id)


@router.patch(
    "/submissions/{submission_id}/grade",
    response_model=SubmissionResponse,
    summary="Оценивание сдачи задания",
)
async def patch_submission_grade(
    submission_id: UUID,
    payload: SubmissionGradeRequest,
    current_user: User = Depends(require_auth("learning:write", roles=LEARNING_GRADE_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> SubmissionResponse:
    """
    Оценивает сдачу задания.

    Args:
        submission_id: UUID сдачи.
        payload: Балл и обратная связь.
        current_user: Преподаватель группы или управляющий сотрудник.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        SubmissionResponse: Оценённая сдача.

    Raises:
        NotFoundError: Если сдача или задание не найдены.
        ForbiddenError: Если нет прав на оценивание.
        UnprocessableError: Если балл вне диапазона `0..max_score`.

    Notes:
        Ставит статус `graded` и пишет событие `assignment.graded` в outbox.

    Examples:
        >>> response = client.patch(
        ...     f"/api/v1/submissions/{submission_id}/grade",
        ...     json={"score": 9, "feedback": "Отлично"},
        ...     headers=teacher_headers,
        ... )
    """
    return await grade_submission(session, current_user, submission_id, payload)


@router.get("/submissions/{submission_id}/file", summary="Скачивание файла сдачи")
async def get_submission_file(
    submission_id: UUID,
    current_user: User = Depends(require_auth("learning:read", roles=LEARNING_READ_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> Response:
    """
    Отдаёт файл сдачи задания преподавателю или студенту-владельцу.

    Args:
        submission_id: UUID сдачи.
        current_user: Преподаватель/управляющий сотрудник или студент-владелец.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        Response: Файл с безопасными заголовками скачивания.

    Raises:
        NotFoundError: Если сдача/файл не найдены или чужой студент пытается
            скачать файл.
        ForbiddenError: Если роль не имеет доступа к файлам сдач.

    Notes:
        Родители файлы сдач не видят.

    Examples:
        >>> response = client.get(f"/api/v1/submissions/{submission_id}/file", headers=headers)
    """
    data, headers, media_type = await download_submission_file(session, current_user, submission_id)

    return Response(content=data, media_type=media_type, headers=headers)


@router.get(
    "/groups/{group_id}/quizzes",
    response_model=list[QuizResponse],
    summary="Тесты группы",
)
async def get_group_quizzes(
    group_id: UUID,
    current_user: User = Depends(require_auth("learning:read", roles=LEARNING_READ_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> list[QuizResponse]:
    """
    Возвращает тесты группы с учётом роли пользователя.

    Args:
        group_id: UUID группы.
        current_user: Сотрудник или активный студент группы.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[QuizResponse]: Тесты группы; студент видит только опубликованные.

    Raises:
        NotFoundError: Если группа недоступна пользователю.
        ForbiddenError: Если роль не имеет доступа к тестам.

    Notes:
        Правильные ответы и вопросы в список не входят.

    Examples:
        >>> response = client.get(f"/api/v1/groups/{group_id}/quizzes", headers=headers)
    """
    return await list_group_quizzes(session, current_user, group_id)


@router.post(
    "/groups/{group_id}/quizzes",
    response_model=QuizResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создание теста группы",
)
async def post_group_quiz(
    group_id: UUID,
    payload: QuizCreateRequest,
    current_user: User = Depends(require_auth("learning:write", roles=LEARNING_WRITE_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> QuizResponse:
    """
    Создаёт тест группы.

    Args:
        group_id: UUID группы.
        payload: Параметры теста.
        current_user: Преподаватель группы или управляющий сотрудник.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        QuizResponse: Созданный тест.

    Raises:
        NotFoundError: Если группа или тема плана не найдены.
        ForbiddenError: Если нет прав на создание теста.
        ConflictError: Если попытаться сразу опубликовать тест без вопросов.
        UnprocessableError: Если параметры теста некорректны.

    Notes:
        Вопросы добавляются через `POST /quizzes/{id}/questions`, затем тест
        публикуется через `PATCH /quizzes/{id}`.

    Examples:
        >>> response = client.post(f"/api/v1/groups/{group_id}/quizzes", json={...}, headers=headers)
    """
    return await create_quiz(session, current_user, group_id, payload)


@router.get("/quizzes/{quiz_id}", response_model=QuizDetailResponse, summary="Тест с вопросами")
async def get_quiz(
    quiz_id: UUID,
    current_user: User = Depends(require_auth("learning:read", roles=LEARNING_WRITE_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> QuizDetailResponse:
    """
    Возвращает тест с вопросами и правильными ответами для сотрудника.

    Args:
        quiz_id: UUID теста.
        current_user: Преподаватель группы или управляющий сотрудник.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        QuizDetailResponse: Тест и его вопросы с правильными ответами.

    Raises:
        NotFoundError: Если тест или группа не видимы.
        ForbiddenError: Если нет прав на просмотр вопросов теста.

    Notes:
        Студентам полный тест недоступен.

    Examples:
        >>> response = client.get(f"/api/v1/quizzes/{quiz_id}", headers=teacher_headers)
    """
    return await get_quiz_detail(session, current_user, quiz_id)


@router.patch("/quizzes/{quiz_id}", response_model=QuizResponse, summary="Изменение теста")
async def patch_quiz(
    quiz_id: UUID,
    payload: QuizUpdateRequest,
    current_user: User = Depends(require_auth("learning:write", roles=LEARNING_WRITE_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> QuizResponse:
    """
    Частично обновляет параметры теста и его статус.

    Args:
        quiz_id: UUID теста.
        payload: Изменяемые поля теста.
        current_user: Преподаватель группы или управляющий сотрудник.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        QuizResponse: Обновлённый тест.

    Raises:
        NotFoundError: Если тест или группа не видимы.
        ForbiddenError: Если нет прав на изменение теста.
        ConflictError: Если публикация не имеет вопросов.
        UnprocessableError: Если окно доступности или тема плана некорректны.

    Notes:
        При переходе в `published` пишет событие `quiz.published` в outbox.

    Examples:
        >>> response = client.patch(
        ...     f"/api/v1/quizzes/{quiz_id}",
        ...     json={"status": "published"},
        ...     headers=teacher_headers,
        ... )
    """
    return await update_quiz(session, current_user, quiz_id, payload)


@router.post(
    "/quizzes/{quiz_id}/questions",
    response_model=QuizQuestionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Добавление вопроса теста",
)
async def post_quiz_question(
    quiz_id: UUID,
    payload: QuizQuestionInput,
    current_user: User = Depends(require_auth("learning:write", roles=LEARNING_WRITE_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> QuizQuestionResponse:
    """
    Добавляет вопрос в тест-черновик.

    Args:
        quiz_id: UUID теста.
        payload: Тип, текст, варианты, правильный ответ и баллы.
        current_user: Преподаватель группы или управляющий сотрудник.
        session: Асинхронная сессия SQLAlchemy.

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
        >>> response = client.post(
        ...     f"/api/v1/quizzes/{quiz_id}/questions",
        ...     json={"type": "short_text", "text": "Язык?", "correct_answer": "Python"},
        ...     headers=teacher_headers,
        ... )
    """
    return await add_quiz_question(session, current_user, quiz_id, payload)


@router.post(
    "/quizzes/{quiz_id}/attempts",
    response_model=QuizAttemptStartResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Старт попытки теста",
)
async def post_quiz_attempt(
    request: Request,
    response: Response,
    quiz_id: UUID,
    current_user: User = Depends(require_auth("learning:write", roles=LEARNING_SUBMISSION_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> QuizAttemptStartResponse:
    """
    Начинает попытку прохождения теста или возвращает активную.

    Args:
        request: Текущий HTTP-запрос для rate limiting.
        response: Объект ответа для заголовков `X-RateLimit-*`.
        quiz_id: UUID теста.
        current_user: Активный студент группы теста.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        QuizAttemptStartResponse: Попытка с вопросами без правильных ответов.

    Raises:
        RateLimitError: При превышении лимита `rl:quiz:start:{user_id}`.
        NotFoundError: Если тест не найден или студент не в группе.
        ConflictError: Если тест не опубликован, окно закрыто, лимит попыток
            исчерпан или нет вопросов.

    Notes:
        Правильные ответы студенту не отдаются; повторный старт возвращает
        активную неистёкшую попытку.

    Examples:
        >>> response = client.post(f"/api/v1/quizzes/{quiz_id}/attempts", headers=student_headers)
    """
    await enforce_rate_limit(
        request,
        response,
        RateLimitScope.QUIZ_START,
        str(current_user.id),
        limit=settings.quiz_start_rate_limit,
        window_seconds=settings.quiz_start_rate_window_seconds,
    )

    return await start_quiz_attempt(session, current_user, quiz_id)


@router.post(
    "/quiz-attempts/{attempt_id}/submit",
    response_model=QuizAttemptResultResponse,
    summary="Завершение попытки теста",
)
async def post_quiz_attempt_submit(
    attempt_id: UUID,
    payload: QuizAttemptSubmitRequest,
    current_user: User = Depends(require_auth("learning:write", roles=LEARNING_SUBMISSION_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> QuizAttemptResultResponse:
    """
    Завершает попытку теста и автоматически проверяет ответы.

    Args:
        attempt_id: UUID попытки.
        payload: Ответы студента по UUID вопросов.
        current_user: Студент-владелец попытки.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        QuizAttemptResultResponse: Результат попытки без правильных ответов.

    Raises:
        NotFoundError: Если попытка не найдена или принадлежит другому студенту.
        ConflictError: Если попытка уже завершена (`attempt_already_completed`)
            или истекла (`attempt_expired`).

    Notes:
        Автопроверка поддерживает `single_choice`, `multiple_choice` (без
        частичного балла) и `short_text`.

    Examples:
        >>> response = client.post(
        ...     f"/api/v1/quiz-attempts/{attempt_id}/submit",
        ...     json={"answers": {"<question_id>": "Python"}},
        ...     headers=student_headers,
        ... )
    """
    return await submit_quiz_attempt(session, current_user, attempt_id, payload)


__all__ = ["router"]
