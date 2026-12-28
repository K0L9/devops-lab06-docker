"""Obsługa bazy PostgreSQL. Parametry połączenia pochodzą ze zmiennych środowiskowych."""
import logging
import os
import time

import psycopg

log = logging.getLogger("app.db")


def is_configured() -> bool:
    """Bez DB_HOST aplikacja działa samodzielnie, bez bazy (zwykłe `docker run`)."""
    return bool(os.getenv("DB_HOST"))


def get_connection() -> psycopg.Connection:
    return psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("POSTGRES_DB"),
        user=os.getenv("POSTGRES_USER"),
        password=os.getenv("POSTGRES_PASSWORD"),
        connect_timeout=3,
    )


def check_connection() -> bool:
    """Zwraca True, jeśli baza odpowiada na `SELECT 1`."""
    try:
        with get_connection() as conn:
            conn.execute("SELECT 1")
        return True
    except psycopg.Error as exc:
        log.warning("Brak połączenia z bazą: %s", exc)
        return False


def init_db(retries: int = 10, delay: float = 2.0) -> None:
    """Tworzy tabelę `notes`. Ponawia próby, bo baza może startować dłużej niż aplikacja."""
    for attempt in range(1, retries + 1):
        try:
            with get_connection() as conn:
                conn.execute(
                    "CREATE TABLE IF NOT EXISTS notes ("
                    " id SERIAL PRIMARY KEY,"
                    " text TEXT NOT NULL,"
                    " created_at TIMESTAMPTZ NOT NULL DEFAULT now())"
                )
            log.info("Baza gotowa")
            return
        except psycopg.Error as exc:
            log.warning("Próba %d/%d, baza niedostępna: %s", attempt, retries, exc)
            time.sleep(delay)
    log.error("Nie udało się połączyć z bazą, /health zwróci 503")


def add_note(text: str) -> dict:
    with get_connection() as conn:
        row = conn.execute(
            "INSERT INTO notes (text) VALUES (%s) RETURNING id, text", (text,)
        ).fetchone()
    return {"id": row[0], "text": row[1]}


def list_notes() -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute("SELECT id, text FROM notes ORDER BY id").fetchall()
    return [{"id": r[0], "text": r[1]} for r in rows]
