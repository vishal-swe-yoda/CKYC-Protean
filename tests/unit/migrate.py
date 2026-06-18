from pathlib import Path

import pytest

from database import migrate


def test_migration_files_are_sorted(tmp_path: Path) -> None:
    (tmp_path / "002Second.sql").write_text("select 2", encoding="utf-8")
    (tmp_path / "001First.sql").write_text("select 1", encoding="utf-8")

    assert [path.name for path in migrate.migration_files(tmp_path)] == [
        "001First.sql",
        "002Second.sql",
    ]


def test_checksum_is_stable() -> None:
    assert migrate.checksum("select 1") == migrate.checksum("select 1")
    assert migrate.checksum("select 1") != migrate.checksum("select 2")


class Cursor:
    def __init__(self, connection: "Connection") -> None:
        self.connection = connection

    def __enter__(self) -> "Cursor":
        return self

    def __exit__(self, exc_type, exc, traceback) -> None:
        return None

    def execute(self, sql: str, params: tuple[str, str] | None = None) -> None:
        self.connection.executed.append(sql)
        if params:
            self.connection.applied[params[0]] = params[1]

    def fetchall(self) -> list[tuple[str, str]]:
        return list(self.connection.applied.items())


class Transaction:
    def __enter__(self) -> "Transaction":
        return self

    def __exit__(self, exc_type, exc, traceback) -> None:
        return None


class Connection:
    def __init__(self, applied: dict[str, str] | None = None) -> None:
        self.applied = applied or {}
        self.executed: list[str] = []

    def __enter__(self) -> "Connection":
        return self

    def __exit__(self, exc_type, exc, traceback) -> None:
        return None

    def cursor(self) -> Cursor:
        return Cursor(self)

    def transaction(self) -> Transaction:
        return Transaction()


def test_apply_migrations_skips_matching_checksum(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    sql = "CREATE TABLE example(id INTEGER);"
    path = tmp_path / "001CreateExample.sql"
    path.write_text(sql, encoding="utf-8")
    connection = Connection(applied={path.name: migrate.checksum(sql)})
    monkeypatch.setattr(migrate, "connect", lambda: connection)

    results = migrate.apply_migrations(tmp_path)

    assert results[0].status == "SKIPPED"


def test_apply_migrations_rejects_changed_applied_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = tmp_path / "001CreateExample.sql"
    path.write_text("CREATE TABLE example(id INTEGER);", encoding="utf-8")
    connection = Connection(applied={path.name: "old-checksum"})
    monkeypatch.setattr(migrate, "connect", lambda: connection)

    with pytest.raises(RuntimeError, match="different checksum"):
        migrate.apply_migrations(tmp_path)
