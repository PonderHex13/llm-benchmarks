import logging
import os

log = logging.getLogger(__name__)


def settings() -> dict:
    return {
        "host": os.environ.get("DB_HOST", "localhost"),
        "port": int(os.environ.get("DB_PORT", "5432")),
        "name": os.environ["DB_NAME"],
        "user": os.environ["DB_USER"],
        "password": os.environ["DB_PASSWORD"],
    }


def connect():
    s = settings()
    log.info("connecting to database %s on %s:%s as %s", s["name"], s["host"], s["port"], s["user"])
    # real driver call omitted in this sketch
    return s
