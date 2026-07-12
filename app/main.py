import json
import time
from pathlib import Path

from fastapi import FastAPI
from sqlalchemy import text

from app.config.database import engine
from app.config.settings import settings

app = FastAPI(title=settings.APP_NAME, debug=settings.DEBUG)

LOG_PATH = Path(__file__).resolve().parent.parent / "debug-43a26a.log"


def _debug_log(hypothesis_id: str, location: str, message: str, data: dict, run_id: str = "pre-fix") -> None:
    # region agent log
    entry = {
        "sessionId": "43a26a",
        "runId": run_id,
        "hypothesisId": hypothesis_id,
        "location": location,
        "message": message,
        "data": data,
        "timestamp": int(time.time() * 1000),
    }
    with LOG_PATH.open("a", encoding="utf-8") as log_file:
        log_file.write(json.dumps(entry) + "\n")
    # endregion


@app.get("/")
def root():
    return {"message": "FastAPI Chatroom API", "status": "running"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/debug/pgadmin-check")
def pgadmin_check():
    db_url = settings.DATABASE_URL
    safe_url = db_url.replace("123456", "***")

    # region agent log
    _debug_log(
        "A",
        "main.py:pgadmin_check",
        "Docker internal DB URL in use",
        {"database_url": safe_url, "expected_pgadmin_port": 5433},
    )
    # endregion

    try:
        with engine.connect() as conn:
            row = conn.execute(text("SELECT current_database(), current_user")).fetchone()

        # region agent log
        _debug_log(
            "C",
            "main.py:pgadmin_check",
            "Docker Postgres reachable from FastAPI",
            {"database": row[0], "user": row[1], "status": "ok"},
        )
        # endregion

        return {
            "docker_postgres": "healthy",
            "database": row[0],
            "user": row[1],
            "pgadmin_settings": {
                "host": "localhost",
                "port": 5433,
                "username": "postgres",
                "password": "123456",
                "database": "chatroom",
            },
            "warning": "Do not use port 5432 in pgAdmin. Port 5432 is your local Windows PostgreSQL.",
        }
    except Exception as exc:
        # region agent log
        _debug_log(
            "C",
            "main.py:pgadmin_check",
            "Docker Postgres connection failed",
            {"error_type": type(exc).__name__, "error": str(exc)},
        )
        # endregion
        return {"docker_postgres": "failed", "error": str(exc)}
