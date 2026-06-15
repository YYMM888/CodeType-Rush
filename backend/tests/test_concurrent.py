import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest
import threading
import time
from app.services.file_service import read_json, write_json
from app.services import question_service

TEST_FILE = "concurrent_test.json"


@pytest.fixture(autouse=True)
def cleanup():
    write_json(TEST_FILE, [])
    write_json("questions.json", [])
    yield
    write_json(TEST_FILE, [])
    write_json("questions.json", [])


class TestConcurrentAccess:
    def test_concurrent_writes(self):
        errors = []
        num_threads = 10

        def writer(thread_id):
            try:
                for i in range(5):
                    data = read_json(TEST_FILE, default=[])
                    data.append({"thread": thread_id, "iteration": i})
                    write_json(TEST_FILE, data)
                    time.sleep(0.01)
            except Exception as e:
                errors.append(e)

        threads = [threading.Thread(target=writer, args=(t,)) for t in range(num_threads)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert len(errors) == 0
        data = read_json(TEST_FILE, default=[])
        assert len(data) > 0

    def test_concurrent_question_adds(self):
        errors = []
        num_threads = 5

        def adder(thread_id):
            try:
                for i in range(3):
                    question_service.add_question(
                        f"thread_{thread_id}_q_{i}", level=1
                    )
            except Exception as e:
                errors.append(e)

        threads = [threading.Thread(target=adder, args=(t,)) for t in range(num_threads)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert len(errors) == 0
        all_q = question_service.get_all_questions()
        assert len(all_q) == num_threads * 3

    def test_read_corrupted_file(self):
        from app.config import DATA_DIR
        test_path = DATA_DIR / TEST_FILE
        backup_path = test_path.with_suffix(".bak")
        backup_path.unlink(missing_ok=True)
        test_path.write_text("{invalid json", encoding="utf-8")

        result = read_json(TEST_FILE, default=["fallback"])
        assert result == ["fallback"]

    def test_read_empty_file(self):
        from app.config import DATA_DIR
        test_path = DATA_DIR / TEST_FILE
        test_path.write_text("", encoding="utf-8")

        result = read_json(TEST_FILE, default=[])
        assert result == []

    def test_read_nonexistent_file(self):
        result = read_json("does_not_exist.json", default={"empty": True})
        assert result == {"empty": True}

    def test_backup_and_recovery(self):
        write_json(TEST_FILE, [{"data": "first"}])
        write_json(TEST_FILE, [{"data": "good"}])

        from app.config import DATA_DIR
        test_path = DATA_DIR / TEST_FILE
        test_path.write_text("corrupted!", encoding="utf-8")

        result = read_json(TEST_FILE, default=[])
        assert result == [{"data": "first"}]
