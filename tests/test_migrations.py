from pathlib import Path

from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.config import Config
from alembic.migration import MigrationContext
from alembic.script import ScriptDirectory
from sqlalchemy import create_engine, inspect

import database
from models import Base


SCRIPT_LOCATION = str(Path(__file__).resolve().parent.parent / "alembic")

# Revision already stamped in existing local databases.
BASELINE_REVISION = "018c8749207a"


def _alembic_config() -> Config:
    # Built without alembic.ini so the tests keep their logging setup.
    config = Config()
    config.set_main_option("script_location", SCRIPT_LOCATION)

    return config


def test_baseline_keeps_the_existing_revision_id():
    script = ScriptDirectory.from_config(_alembic_config())

    assert script.get_bases() == [BASELINE_REVISION]


def test_migrations_build_the_model_schema_on_an_empty_database(
    tmp_path, monkeypatch
):
    url = f"sqlite:///{tmp_path / 'empty.db'}"
    monkeypatch.setattr(database, "DATABASE_URL", url)

    command.upgrade(_alembic_config(), "head")

    engine = create_engine(url)

    with engine.connect() as connection:
        context = MigrationContext.configure(connection)

        assert compare_metadata(context, Base.metadata) == []

    command.downgrade(_alembic_config(), "base")

    assert "articles" not in inspect(engine).get_table_names()

    engine.dispose()
