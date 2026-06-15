import json
import time
from collections import deque
from pathlib import Path
from threading import Lock

from app.config import LOG_DIR

_log_cache: deque = deque(maxlen=1000)
_lock = Lock()
LOG_FILE = LOG_DIR / "app.log"


def log(level: str, module: str, message: str, extra: dict | None = None) -> None:
    entry = {
        "timestamp": time.time(),
        "level": level,
        "module": module,
        "message": message,
        "extra": extra or {},
    }
    with _lock:
        _log_cache.append(entry)
        try:
            with open(LOG_FILE, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        except IOError:
            pass


def get_recent_logs(count: int = 100) -> list[dict]:
    with _lock:
        items = list(_log_cache)
    return items[-count:]


def clear_logs() -> None:
    with _lock:
        _log_cache.clear()
        try:
            LOG_FILE.write_text("", encoding="utf-8")
        except IOError:
            pass
