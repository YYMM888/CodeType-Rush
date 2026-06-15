import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest
from app.services import game_service, question_service
from app.services.file_service import write_json


@pytest.fixture(autouse=True)
def reset_data():
    write_json("questions.json", [])
    write_json("sessions.json", [])
    yield
    write_json("questions.json", [])
    write_json("sessions.json", [])


@pytest.fixture
def seeded_questions():
    for i in range(5):
        question_service.add_question(f"code_{i} = {i}", level=1)
    for i in range(3):
        question_service.add_question(f"def func_{i}(): pass", level=2)


class TestGameService:
    def test_start_game(self, seeded_questions):
        result = game_service.start_game(level=1, player_name="TestPlayer")
        assert result["session_id"]
        assert result["level"]["id"] == 1
        assert result["total_questions"] > 0
        assert result["current_question"]["content"]

    def test_start_game_empty_question_bank(self):
        with pytest.raises(ValueError, match="暂无题目"):
            game_service.start_game(level=1)

    def test_start_game_invalid_level(self, seeded_questions):
        with pytest.raises(ValueError, match="不存在"):
            game_service.start_game(level=99)

    def test_submit_answer_correct(self, seeded_questions):
        result = game_service.start_game(level=1)
        session_id = result["session_id"]
        content = result["current_question"]["content"]

        response = game_service.submit_answer(session_id, content)
        assert response["result"]["accuracy"] == 1.0
        assert response["score"] > 0

    def test_submit_answer_partial(self, seeded_questions):
        result = game_service.start_game(level=1)
        session_id = result["session_id"]
        content = result["current_question"]["content"]

        wrong_input = content[:len(content)//2] + "X" * (len(content) - len(content)//2)
        response = game_service.submit_answer(session_id, wrong_input)
        assert 0 < response["result"]["accuracy"] < 1.0

    def test_submit_answer_empty(self, seeded_questions):
        result = game_service.start_game(level=1)
        session_id = result["session_id"]

        response = game_service.submit_answer(session_id, "")
        assert response["result"]["accuracy"] == 0
        assert response["result"]["correct_chars"] == 0

    def test_submit_answer_invalid_session(self):
        with pytest.raises(ValueError, match="不存在"):
            game_service.submit_answer("fake-session", "code")

    def test_finish_game(self, seeded_questions):
        result = game_service.start_game(level=1)
        session_id = result["session_id"]

        game_service.submit_answer(session_id, result["current_question"]["content"])
        summary = game_service.finish_game(session_id)

        assert summary["session_id"] == session_id
        assert summary["total_score"] > 0
        assert "accuracy" in summary
        assert "speed_cpm" in summary
        assert "passed" in summary

    def test_finish_nonexistent_session(self):
        with pytest.raises(ValueError, match="不存在"):
            game_service.finish_game("fake-id")

    def test_judge_input_exact_match(self, seeded_questions):
        result = game_service._judge_input("hello", "hello")
        assert result["accuracy"] == 1.0
        assert result["correct_chars"] == 5
        assert result["errors"] == []

    def test_judge_input_completely_wrong(self, seeded_questions):
        result = game_service._judge_input("abc", "xyz")
        assert result["accuracy"] == 0.0
        assert result["correct_chars"] == 0

    def test_judge_input_length_mismatch(self, seeded_questions):
        result = game_service._judge_input("abcde", "abc")
        assert result["correct_chars"] == 3
        assert result["total_chars"] == 5

    def test_combo_bonus_not_applied_on_first(self, seeded_questions):
        scoring = {"base_score_per_char": 10, "combo_bonus": 50,
                   "accuracy_bonus_multiplier": 2.0, "speed_bonus_multiplier": 1.5}
        result = {"accuracy": 1.0, "correct_chars": 5, "total_chars": 5}
        score = game_service._calculate_score(result, scoring, combo_streak=1)
        assert score == 5 * 10 * 2  # no combo at streak=1

    def test_combo_bonus_applied_at_streak_2(self, seeded_questions):
        scoring = {"base_score_per_char": 10, "combo_bonus": 50,
                   "accuracy_bonus_multiplier": 2.0, "speed_bonus_multiplier": 1.5}
        result = {"accuracy": 1.0, "correct_chars": 5, "total_chars": 5}
        score = game_service._calculate_score(result, scoring, combo_streak=2)
        assert score == 5 * 10 * 2 + 50 * 1  # combo_bonus * (2-1)

    def test_combo_bonus_scales_with_streak(self, seeded_questions):
        scoring = {"base_score_per_char": 10, "combo_bonus": 50,
                   "accuracy_bonus_multiplier": 2.0, "speed_bonus_multiplier": 1.5}
        result = {"accuracy": 1.0, "correct_chars": 5, "total_chars": 5}
        score = game_service._calculate_score(result, scoring, combo_streak=4)
        assert score == 5 * 10 * 2 + 50 * 3  # combo_bonus * (4-1)

    def test_combo_bonus_zero_when_accuracy_low(self, seeded_questions):
        scoring = {"base_score_per_char": 10, "combo_bonus": 50,
                   "accuracy_bonus_multiplier": 2.0, "speed_bonus_multiplier": 1.5}
        result = {"accuracy": 0.5, "correct_chars": 3, "total_chars": 6}
        score = game_service._calculate_score(result, scoring, combo_streak=0)
        assert score == 3 * 10  # no multiplier, no combo

    def test_combo_streak_tracked_in_session(self, seeded_questions):
        result = game_service.start_game(level=1)
        session_id = result["session_id"]
        content = result["current_question"]["content"]

        resp1 = game_service.submit_answer(session_id, content)
        assert resp1["combo_streak"] == 1

        if not resp1["is_finished"]:
            next_content = resp1["next_question"]["content"]
            resp2 = game_service.submit_answer(session_id, next_content)
            assert resp2["combo_streak"] == 2
            assert resp2["score"] > 0

    def test_combo_resets_on_low_accuracy(self, seeded_questions):
        result = game_service.start_game(level=1)
        session_id = result["session_id"]
        content = result["current_question"]["content"]

        game_service.submit_answer(session_id, content)
        session = game_service.get_session(session_id)
        if session["status"] == "playing":
            resp = game_service.submit_answer(session_id, "")
            assert resp["combo_streak"] == 0

    def test_custom_combo_bonus_value(self, seeded_questions):
        scoring = {"base_score_per_char": 10, "combo_bonus": 100,
                   "accuracy_bonus_multiplier": 2.0, "speed_bonus_multiplier": 1.5}
        result = {"accuracy": 0.9, "correct_chars": 10, "total_chars": 11}
        score = game_service._calculate_score(result, scoring, combo_streak=3)
        # accuracy between 0.8 and 0.95 -> speed_bonus_multiplier
        expected = int(10 * 10 * 1.5) + 100 * 2
        assert score == expected
