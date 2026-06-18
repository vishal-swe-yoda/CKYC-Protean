from dataclasses import dataclass
from pathlib import Path
from time import perf_counter

from database.connection import connect

SCHEMA_DIR = Path(__file__).parent / "schema"

CREATE_MIGRATIONS_TABLE = """
CREATE TABLE IF NOT EXISTS schemaMigrations (
    filename VARCHAR(255) PRIMARY KEY,
    checksum VARCHAR(64) NOT NULL,
    appliedAt TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


@dataclass(frozen=True)
class MigrationResult:
    filename: str
    status: str
    durationMs: int


def migration_files(schema_dir: Path = SCHEMA_DIR) -> list[Path]:
    return sorted(schema_dir.glob("*.sql"))


def checksum(sql: str) -> str:
    from hashlib import sha256

    return sha256(sql.encode("utf-8")).hexdigest()


def applied_migrations(connection) -> dict[str, str]:
    with connection.cursor() as cursor:
        cursor.execute(CREATE_MIGRATIONS_TABLE)
        cursor.execute("SELECT filename, checksum FROM schemaMigrations")
        return dict(cursor.fetchall())


def apply_migrations(schema_dir: Path = SCHEMA_DIR) -> list[MigrationResult]:
    results: list[MigrationResult] = []

    with connect() as connection:
        applied = applied_migrations(connection)

        for path in migration_files(schema_dir):
            started = perf_counter()
            sql = path.read_text(encoding="utf-8")
            sql_checksum = checksum(sql)

            existing_checksum = applied.get(path.name)
            if existing_checksum == sql_checksum:
                results.append(
                    MigrationResult(
                        filename=path.name,
                        status="SKIPPED",
                        durationMs=int((perf_counter() - started) * 1000),
                    )
                )
                continue

            if existing_checksum and existing_checksum != sql_checksum:
                raise RuntimeError(
                    f"Migration {path.name} was already applied with a different checksum"
                )

            with connection.transaction():
                with connection.cursor() as cursor:
                    cursor.execute(sql)
                    cursor.execute(
                        """
                        INSERT INTO schemaMigrations (filename, checksum)
                        VALUES (%s, %s)
                        """,
                        (path.name, sql_checksum),
                    )

            results.append(
                MigrationResult(
                    filename=path.name,
                    status="APPLIED",
                    durationMs=int((perf_counter() - started) * 1000),
                )
            )

    return results


def main() -> None:
    results = apply_migrations()
    for result in results:
        print(f"{result.status} {result.filename} ({result.durationMs}ms)")


if __name__ == "__main__":
    main()
