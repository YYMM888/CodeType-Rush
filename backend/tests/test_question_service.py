import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest
from app.services import question_service
from app.services.file_service import write_json

QUESTIONS_FILE = "questions.json"


@pytest.fixture(autouse=True)
def reset_questions():
    write_json(QUESTIONS_FILE, [])
    yield
    write_json(QUESTIONS_FILE, [])


class TestQuestionService:
    def test_add_question(self):
        q = question_service.add_question("print('hello')", level=1)
        assert q["content"] == "print('hello')"
        assert q["level"] == 1
        assert q["id"]

    def test_add_question_empty_content(self):
        with pytest.raises(ValueError, match="不能为空"):
            question_service.add_question("", level=1)

    def test_add_question_whitespace_only(self):
        with pytest.raises(ValueError, match="不能为空"):
            question_service.add_question("   ", level=1)

    def test_add_question_invalid_level(self):
        with pytest.raises(ValueError, match="1-5"):
            question_service.add_question("print(1)", level=0)
        with pytest.raises(ValueError, match="1-5"):
            question_service.add_question("print(1)", level=6)

    def test_get_all_questions_empty(self):
        result = question_service.get_all_questions()
        assert result == []

    def test_get_questions_by_level(self):
        question_service.add_question("a = 1", level=1)
        question_service.add_question("b = 2", level=2)
        question_service.add_question("c = 3", level=1)

        level1 = question_service.get_questions_by_level(1)
        assert len(level1) == 2

        level2 = question_service.get_questions_by_level(2)
        assert len(level2) == 1

    def test_get_question_by_id(self):
        q = question_service.add_question("x = 1", level=1)
        found = question_service.get_question_by_id(q["id"])
        assert found is not None
        assert found["content"] == "x = 1"

    def test_get_question_by_id_not_found(self):
        result = question_service.get_question_by_id("nonexistent")
        assert result is None

    def test_update_question(self):
        q = question_service.add_question("old", level=1)
        updated = question_service.update_question(q["id"], content="new", level=2)
        assert updated["content"] == "new"
        assert updated["level"] == 2

    def test_update_question_not_found(self):
        result = question_service.update_question("nonexistent", content="x")
        assert result is None

    def test_delete_question(self):
        q = question_service.add_question("delete me", level=1)
        assert question_service.delete_question(q["id"]) is True
        assert question_service.get_question_by_id(q["id"]) is None

    def test_delete_question_not_found(self):
        assert question_service.delete_question("nonexistent") is False

    def test_get_question_count(self):
        question_service.add_question("a", level=1)
        question_service.add_question("b", level=1)
        question_service.add_question("c", level=3)
        counts = question_service.get_question_count()
        assert counts["total"] == 3
        assert counts["level_1"] == 2
        assert counts["level_3"] == 1
