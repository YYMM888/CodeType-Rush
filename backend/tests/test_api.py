import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services.file_service import write_json

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_data():
    write_json("questions.json", [])
    write_json("records.json", [])
    write_json("sessions.json", [])
    yield
    write_json("questions.json", [])
    write_json("records.json", [])
    write_json("sessions.json", [])


class TestHealthAPI:
    def test_health(self):
        res = client.get("/api/system/health")
        assert res.status_code == 200
        assert res.json()["success"] is True

    def test_root(self):
        res = client.get("/")
        assert res.status_code == 200


class TestQuestionsAPI:
    def test_list_empty(self):
        res = client.get("/api/questions")
        assert res.status_code == 200
        assert res.json()["data"] == []

    def test_create_question(self):
        res = client.post("/api/questions", json={
            "content": "x = 1",
            "level": 1,
        })
        assert res.status_code == 200
        assert res.json()["success"] is True
        assert res.json()["data"]["content"] == "x = 1"

    def test_create_question_invalid(self):
        res = client.post("/api/questions", json={
            "content": "",
            "level": 1,
        })
        assert res.status_code == 422

    def test_create_question_invalid_level(self):
        res = client.post("/api/questions", json={
            "content": "x = 1",
            "level": 10,
        })
        assert res.status_code == 422

    def test_get_question(self):
        create_res = client.post("/api/questions", json={"content": "y = 2", "level": 2})
        qid = create_res.json()["data"]["id"]
        res = client.get(f"/api/questions/{qid}")
        assert res.status_code == 200
        assert res.json()["data"]["content"] == "y = 2"

    def test_get_question_not_found(self):
        res = client.get("/api/questions/nonexistent")
        assert res.status_code == 404

    def test_update_question(self):
        create_res = client.post("/api/questions", json={"content": "old", "level": 1})
        qid = create_res.json()["data"]["id"]
        res = client.put(f"/api/questions/{qid}", json={"content": "new"})
        assert res.status_code == 200
        assert res.json()["data"]["content"] == "new"

    def test_delete_question(self):
        create_res = client.post("/api/questions", json={"content": "del", "level": 1})
        qid = create_res.json()["data"]["id"]
        res = client.delete(f"/api/questions/{qid}")
        assert res.status_code == 200
        get_res = client.get(f"/api/questions/{qid}")
        assert get_res.status_code == 404


class TestGameAPI:
    def test_start_game_no_questions(self):
        res = client.post("/api/game/start", json={"level": 1, "player_name": "Test"})
        assert res.status_code == 400

    def test_full_game_flow(self):
        client.post("/api/questions", json={"content": "a = 1", "level": 1})
        client.post("/api/questions", json={"content": "b = 2", "level": 1})

        start_res = client.post("/api/game/start", json={"level": 1, "player_name": "Tester"})
        assert start_res.status_code == 200
        data = start_res.json()["data"]
        session_id = data["session_id"]
        content = data["current_question"]["content"]

        submit_res = client.post("/api/game/submit", json={
            "session_id": session_id,
            "typed_content": content,
        })
        assert submit_res.status_code == 200

        finish_res = client.post("/api/game/finish", json={"session_id": session_id})
        assert finish_res.status_code == 200
        assert finish_res.json()["data"]["total_score"] > 0

    def test_submit_invalid_session(self):
        res = client.post("/api/game/submit", json={
            "session_id": "fake",
            "typed_content": "abc",
        })
        assert res.status_code == 400


class TestRecordsAPI:
    def test_list_empty(self):
        res = client.get("/api/records")
        assert res.status_code == 200
        assert res.json()["data"] == []

    def test_leaderboard_empty(self):
        res = client.get("/api/records/leaderboard")
        assert res.status_code == 200
        assert res.json()["data"] == []
