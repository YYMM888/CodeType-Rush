import time
from app.services.file_service import read_json, write_json
from app.logger import log

RECORDS_FILE = "records.json"


def get_all_records() -> list[dict]:
    return read_json(RECORDS_FILE, default=[])


def save_record(summary: dict) -> dict:
    records = get_all_records()
    record = {
        "session_id": summary["session_id"],
        "player_name": summary["player_name"],
        "level": summary["level"],
        "total_score": summary["total_score"],
        "accuracy": summary["accuracy"],
        "speed_cpm": summary["speed_cpm"],
        "total_time": summary["total_time"],
        "passed": summary["passed"],
        "timestamp": time.time(),
    }
    records.append(record)
    write_json(RECORDS_FILE, records)
    log("info", "record_service", f"Record saved for session {summary['session_id']}")
    return record


def get_records_by_player(player_name: str) -> list[dict]:
    records = get_all_records()
    return [r for r in records if r.get("player_name") == player_name]


def get_records_by_level(level: int) -> list[dict]:
    records = get_all_records()
    return [r for r in records if r.get("level") == level]


def get_leaderboard(level: int | None = None, limit: int = 10) -> list[dict]:
    records = get_all_records()
    if level is not None:
        records = [r for r in records if r.get("level") == level]
    records.sort(key=lambda r: r.get("total_score", 0), reverse=True)
    return records[:limit]


def clear_records() -> bool:
    write_json(RECORDS_FILE, [])
    log("info", "record_service", "All records cleared")
    return True
