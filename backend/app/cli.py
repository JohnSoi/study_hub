"""
Командная строка управления StudyHub (создание администратора и др.).
"""

import argparse
import asyncio
import getpass
import sys
from collections.abc import Sequence
from typing import cast

from app.core import AppError, async_session_factory, dispose_engine
from app.modules.identity import User, create_admin_account


def build_parser() -> argparse.ArgumentParser:
    """
    Создаёт парсер аргументов командной строки StudyHub.

    Returns:
        argparse.ArgumentParser: Парсер с подкомандой `create_admin`.

    Notes:
        Подкоманда `create_admin` создаёт первого администратора системы;
        пароль можно передать флагом `--password` или ввести интерактивно.

    Examples:
        >>> parser = build_parser()
        >>> args = parser.parse_args(["create_admin", "--email", "admin@example.com"])
    """
    parser: argparse.ArgumentParser = argparse.ArgumentParser(
        prog="python -m app.cli",
        description="Управление StudyHub из командной строки.",
    )
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser] = parser.add_subparsers(
        dest="command",
        required=True,
    )
    create_admin_parser: argparse.ArgumentParser = subparsers.add_parser(
        "create_admin",
        help="Создать администратора системы.",
    )
    create_admin_parser.add_argument("--email", default=None, help="Email администратора.")
    create_admin_parser.add_argument(
        "--password",
        default=None,
        help="Пароль администратора (если не указан — запрос через getpass).",
    )
    create_admin_parser.add_argument(
        "--full-name",
        default="Администратор",
        help="Полное имя администратора.",
    )

    return parser


async def run_create_admin(args: argparse.Namespace) -> int:
    """
    Создаёт администратора по разобранным аргументам CLI.

    Args:
        args: Пространство имён argparse с полями `email`, `password`, `full_name`.

    Returns:
        int: Код возврата (`0` при успехе, `1` при ошибке).

    Notes:
        Если email или пароль не переданы флагами, запрашивает их интерактивно.
        Сообщения об ошибках не содержат значений секретов.

    Examples:
        >>> code = await run_create_admin(args)
    """
    provided_email: str | None = cast(str | None, args.email)
    provided_password: str | None = cast(str | None, args.password)
    full_name: str = cast(str, args.full_name)
    email: str = provided_email if provided_email is not None else input("Email администратора: ")
    password: str = provided_password if provided_password is not None else getpass.getpass("Пароль администратора: ")
    user: User | None = None

    if not email.strip() or not password:
        print("Email и пароль обязательны.", file=sys.stderr)
        return 1

    try:
        async with async_session_factory() as session:
            user = await create_admin_account(
                session,
                email=email,
                password=password,
                full_name=full_name,
            )
    except AppError as exc:
        print(f"Ошибка: {exc.message}", file=sys.stderr)
        return 1
    finally:
        await dispose_engine()

    print(f"Администратор создан: {user.id}")

    return 0


def main(argv: Sequence[str] | None = None) -> int:
    """
    Точка входа CLI StudyHub.

    Args:
        argv: Аргументы командной строки; по умолчанию `sys.argv[1:]`.

    Returns:
        int: Код возврата процесса.

    Notes:
        Выполняет выбранную подкоманду и возвращает код для `SystemExit`.

    Examples:
        >>> exit_code = main(["create_admin", "--email", "admin@example.com"])
    """
    parser: argparse.ArgumentParser = build_parser()
    args: argparse.Namespace = parser.parse_args(argv)

    if args.command == "create_admin":
        return asyncio.run(run_create_admin(args))

    print("Неизвестная команда.", file=sys.stderr)

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
