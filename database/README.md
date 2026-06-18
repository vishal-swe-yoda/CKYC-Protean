# Migrations

Run SQL files in `database/schema` in numeric order with:

```powershell
uv run python -m database.migrate
```

Applied files are tracked in the `schemaMigrations` table by filename and checksum.
