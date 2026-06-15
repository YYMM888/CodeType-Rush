import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest
from app.services import record_service
from app.services.file_service import write_json

RECORDS_FILE = "records.json"


@pytest.fixture(autouse=True)
def reset_records():
    write_json(RECORDS_FILE, [])
    yield
    write_json(RECORDS_FILE, [])


def _make_summary(player="Player1", level=1, score=100, passed=True):
    return {
        "session_id": f"session-{player}-{level}",
        "player_name": player,
        "level": level,
        "total_score": score,
        "accuracy": 0.95,
        "speed_cpm": 45.0,
        "total_time": 30.0,
        "passed": passed,
    }


class TestRecordService:
    def test_save_record(self):
        summary = _make_summary()
        record = record_service.save_record(summary)
        assert record["player_name"] == "Player1"
        assert record["total_score"] == 100
        assert "timestamp" in record

    def test_get_all_records(self):
        record_service.save_record(_make_summary("A", 1, 100))
        record_service.save_record(_make_summary("B", 2, 200))
        records = record_service.get_all_records()
        assert len(records) == 2

    def test_get_records_by_player(self):
        record_service.save_record(_make_summary("Alice", 1, 100))
        record_service.save_record(_make_summary("Bob", 1, 150))
        record_service.save_record(_make_summary("Alice", 2, 200))

        alice_records = record_service.get_records_by_player("Alice")
        assert len(alice_records) == 2

    def test_get_records_by_level(self):
        record_service.save_record(_make_summary("A", 1, 100))
        record_service.save_record(_make_summary("B", 2, 200))
        record_service.save_record(_make_summary("C", 1, 300))

        level1 = record_service.get_records_by_level(1)
        assert len(level1) == 2

    def test_leaderboard(self):
        record_service.save_record(_make_summary("A", 1, 100))
        record_service.save_record(_make_summary("B", 1, 300))
        record_service.save_record(_make_summary("C", 1, 200))

        board = record_service.get_leaderboard(level=1, limit=2)
        assert len(board) == 2
        assert board[0]["total_score"] == 300
        assert board[1]["total_score"] == 200

    def test_clear_records(self):
        record_service.save_record(_make_summary())
        record_service.clear_records()
        assert record_service.get_all_records() == []
