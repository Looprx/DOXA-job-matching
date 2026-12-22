"""Open short read-only transactions, lazily, for the public listings API."""

import os
from collections.abc import Iterator
from contextlib import contextmanager
from functools import lru_cache
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from sqlalchemy import Connection, Engine


class DatabaseUnavailable(Exception):
    """A safe signal to the API. Never include a DSN or a driver error."""


@lru_cache(maxsize=1)
def _engine() -> "Engine":
    from sqlalchemy import create_engine
    from sqlalchemy.engine import make_url
    from sqlalchemy.pool import NullPool

    url = make_url(os.environ.get("DOXA_DATABASE_URL", ""))
    if url.drivername not in {"postgresql", "postgresql+psycopg"}:
        raise DatabaseUnavailable
    # The local lab uses a fresh connection per request. No idle pool on the laptop.
    return create_engine(
        url.set(drivername="postgresql+psycopg"),
        poolclass=NullPool,
        hide_parameters=True,
        connect_args={"connect_timeout": 3, "options": "-c statement_timeout=4000"},
    )


@contextmanager
def read_only() -> Iterator["Connection"]:
    try:
        from sqlalchemy.exc import SQLAlchemyError
    except ImportError:
        raise DatabaseUnavailable from None
    try:
        with _engine().begin() as connection:
            # Count and page must see the same committed rows.
            connection.exec_driver_sql(
                "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"
            )
            yield connection
    except (ImportError, SQLAlchemyError, ValueError, TypeError, OSError):
        raise DatabaseUnavailable from None
