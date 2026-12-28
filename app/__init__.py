"""Prosta aplikacja Flask: strona główna, /health i notatki zapisywane w PostgreSQL."""
import logging
import os
import socket

import psycopg
from flask import Flask, jsonify, render_template, request

from . import db


def create_app(testing: bool = False) -> Flask:
    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")

    app = Flask(__name__)
    app.json.ensure_ascii = False                       # polskie znaki w odpowiedziach JSON
    app_env = os.getenv("APP_ENV", "development")

    if db.is_configured() and not testing:
        db.init_db()

    @app.errorhandler(psycopg.Error)
    def database_error(exc):
        """Awaria bazy = czytelna odpowiedź 503 zamiast błędu 500."""
        app.logger.error("Błąd bazy: %s", exc)
        return jsonify(error="baza niedostępna"), 503

    def database_state() -> str:
        if not db.is_configured():
            return "not configured"
        return "connected" if db.check_connection() else "disconnected"

    @app.get("/")
    def index():
        state = database_state()
        notes = db.list_notes() if state == "connected" else []
        return render_template("index.html", app_env=app_env, database=state,
                               hostname=socket.gethostname(), notes=notes)

    @app.get("/health")
    def health():
        """Stan aplikacji i połączenia z bazą. 503 = baza powinna działać, a nie działa."""
        state = database_state()
        ok = state != "disconnected"
        return jsonify(status="ok" if ok else "degraded", database=state,
                       app_env=app_env), (200 if ok else 503)

    @app.get("/api/notes")
    def get_notes():
        if not db.is_configured():
            return jsonify(error="aplikacja działa bez bazy"), 503
        return jsonify(db.list_notes())

    @app.post("/api/notes")
    def create_note():
        if not db.is_configured():
            return jsonify(error="aplikacja działa bez bazy"), 503
        data = request.get_json(silent=True)
        text = str(data.get("text", "")).strip() if isinstance(data, dict) else ""
        if not text:
            return jsonify(error="pole 'text' jest wymagane"), 400
        return jsonify(db.add_note(text)), 201

    return app
