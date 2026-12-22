"""One short database transaction per optional account operation."""

import os
from collections.abc import Iterator
from functools import lru_cache

from fastapi import HTTPException
from sqlalchemy import Connection, Engine, create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.pool import NullPool


@lru_cache(maxsize=1)
def account_engine() -> Engine:
    url = make_url(os.environ["DOXA_ACCOUNTS_URL"])
    if url.drivername not in {"postgresql", "postgresql+psycopg"} or url.username != "doxa_api":
        raise ValueError("Use the dedicated API role")
    return create_engine(
        url.set(drivername="postgresql+psycopg"),
        poolclass=NullPool,
        hide_parameters=True,
        connect_args={"connect_timeout": 3, "options": "-c statement_timeout=4000"},
    )


def transaction() -> Iterator[Connection]:
    try:
        with account_engine().begin() as db:
            yield db
    except IntegrityError:
        raise HTTPException(
            409, "This change conflicts with an existing record or its status."
        ) from None
    except (ValueError, KeyError, SQLAlchemyError, OSError, TypeError):
        raise HTTPException(503, "The account database is unavailable.") from None
