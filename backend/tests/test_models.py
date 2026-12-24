"""
Тесты реестра ORM-моделей и линейности миграций Alembic.
"""

from pathlib import Path

from alembic.config import Config
from alembic.script import ScriptDirectory

from app.core import Base, TokenType, UserRole, build_enum_check
from app.modules import import_all_models
from tests.consts import EXPECTED_TABLES

import_all_models()


def test_enum_types_are_str_enums_and_build_sql_checks() -> None:
    """Проверяет, что перечисления совместимы со строками и строят SQL CHECK."""
    assert isinstance(UserRole.STUDENT, str)
    assert str(UserRole.STUDENT) == "student"
    assert UserRole.STUDENT.value == "student"
    assert build_enum_check("type", TokenType) == "type IN ('access', 'refresh')"


def test_all_models_registered_in_metadata() -> None:
    """Проверяет наличие всех 44 таблиц §18 в метаданных моделей."""
    assert set(Base.metadata.tables) == EXPECTED_TABLES


def test_key_constraints_and_indexes_exist() -> None:
    """Проверяет ключевые ограничения и индексы схемы."""
    users = Base.metadata.tables["users"]
    assert any(constraint.name == "ck_users_role_valid" for constraint in users.constraints)
    assert any(index.name == "uq_users_email_lower" for index in users.indexes)

    courses = Base.metadata.tables["courses"]
    assert any(index.name == "uq_courses_slug_lower" for index in courses.indexes)

    group_teachers = Base.metadata.tables["group_teachers"]
    assert any(index.name == "uq_group_teachers_active" for index in group_teachers.indexes)
    assert any(index.name == "uq_group_teachers_primary_active" for index in group_teachers.indexes)

    subscription_ledger = Base.metadata.tables["subscription_ledger"]
    assert any(index.name == "uq_subscription_ledger_charge_reference" for index in subscription_ledger.indexes)


def test_migrations_form_single_linear_chain_per_table() -> None:
    """Проверяет, что миграции образуют линейную цепочку из 44 ревизий."""
    backend_dir: Path = Path(__file__).resolve().parents[1]
    config: Config = Config(str(backend_dir / "alembic.ini"))
    config.set_main_option("script_location", str(backend_dir / "alembic"))
    script: ScriptDirectory = ScriptDirectory.from_config(config)
    revisions = list(script.walk_revisions())

    assert len(revisions) == len(EXPECTED_TABLES)
    heads = script.get_heads()
    assert len(heads) == 1
    bases = script.get_bases()
    assert len(bases) == 1

    for revision in revisions:
        assert revision.down_revision is None or isinstance(revision.down_revision, str)
