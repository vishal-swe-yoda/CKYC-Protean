from pathlib import Path


def test_schema_files_are_ordered_for_foreign_keys() -> None:
    schema_dir = Path("database/schema")
    files = [path.name for path in sorted(schema_dir.glob("*.sql"))]

    assert files == [
        "001CreateTenants.sql",
        "002CreateSearchSessions.sql",
        "003CreateApiLogs.sql",
        "004CreateKycRecordsCache.sql",
        "005CreateRegistrationsQueue.sql",
    ]


def test_audit_schema_has_idempotency_unique_index() -> None:
    sql = Path("database/schema/003CreateApiLogs.sql").read_text()

    assert "idxApiLogsIdempotency" in sql
    assert "WHERE idempotencyKey IS NOT NULL" in sql
