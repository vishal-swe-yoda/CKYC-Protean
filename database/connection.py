from collections.abc import Iterator

import psycopg
from pydantic_settings import BaseSettings, SettingsConfigDict


class DatabaseSettings(BaseSettings):
    database_url: str = "postgresql://ckyc:ckyc@localhost:5432/ckyc"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


def connect(settings: DatabaseSettings | None = None) -> psycopg.Connection:
    active_settings = settings or DatabaseSettings()
    return psycopg.connect(active_settings.database_url)


def transaction(settings: DatabaseSettings | None = None) -> Iterator[psycopg.Connection]:
    with connect(settings) as connection:
        with connection.transaction():
            yield connection
