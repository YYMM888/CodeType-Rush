import json
import shutil
import tempfile
from pathlib import Path
from threading import RLock

from app.config import DATA_DIR
from app.logger import log

_file_locks: dict[str, RLock] = {}
_global_lock = RLock()


def _get_lock(file_path: str) -> RLock:
    with _global_lock:
        if file_path not in _file_locks:
            _file_locks[file_path] = RLock()
        return _file_locks[file_path]


def read_json(filename: str, default=None):
    file_path = DATA_DIR / filename
    lock = _get_lock(str(file_path))
    with lock:
        if not file_path.exists():
            log("warn", "file_service", f"File not found: {filename}, using default")
            return default if default is not None else []
        try:
            content = file_path.read_text(encoding="utf-8")
            if not content.strip():
                log("warn", "file_service", f"Empty file: {filename}")
                return default if default is not None else []
            data = json.loads(content)
            return data
        except json.JSONDecodeError as e:
            log("error", "file_service", f"JSON decode error in {filename}: {e}")
            if _try_recover(file_path):
                try:
                    recovered = json.loads(file_path.read_text(encoding="utf-8"))
                    log("info", "file_service", f"Read recovered data from {filename}")
                    return recovered
                except (json.JSONDecodeError, IOError):
                    pass
            return default if default is not None else []
        except IOError as e:
            log("error", "file_service", f"IO error reading {filename}: {e}")
            return default if default is not None else []


def write_json(filename: str, data) -> bool:
    file_path = DATA_DIR / filename
    lock = _get_lock(str(file_path))
    with lock:
        return _write_json_unlocked(file_path, data)


def _write_json_unlocked(file_path: Path, data) -> bool:
    try:
        _backup(file_path)
        tmp_fd, tmp_path = tempfile.mkstemp(
            dir=str(DATA_DIR), suffix=".tmp", prefix=".write_"
        )
        try:
            with open(tmp_fd, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            Path(tmp_path).replace(file_path)
        except Exception:
            Path(tmp_path).unlink(missing_ok=True)
            raise
        log("info", "file_service", f"Successfully wrote {file_path.name}")
        return True
    except Exception as e:
        log("error", "file_service", f"Failed to write {file_path.name}: {e}")
        return False


def read_modify_write(filename: str, modifier, default=None):
    """Atomically read, modify, and write back a JSON file.
    `modifier` receives the current data and must return the new data."""
    file_path = DATA_DIR / filename
    lock = _get_lock(str(file_path))
    with lock:
        if not file_path.exists():
            data = default if default is not None else []
        else:
            try:
                content = file_path.read_text(encoding="utf-8")
                if not content.strip():
                    data = default if default is not None else []
                else:
                    data = json.loads(content)
            except (json.JSONDecodeError, IOError):
                data = default if default is not None else []
        new_data = modifier(data)
        _write_json_unlocked(file_path, new_data)
        return new_data


def _backup(file_path: Path) -> None:
    if file_path.exists():
        backup_path = file_path.with_suffix(".bak")
        try:
            shutil.copy2(str(file_path), str(backup_path))
        except IOError:
            pass


def _try_recover(file_path: Path) -> bool:
    backup_path = file_path.with_suffix(".bak")
    if backup_path.exists():
        try:
            shutil.copy2(str(backup_path), str(file_path))
            log("info", "file_service", f"Recovered {file_path.name} from backup")
            return True
        except IOError:
            pass
    return False
