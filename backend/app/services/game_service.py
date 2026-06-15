import time
import uuid
import random

from app.services.file_service import read_json, write_json
from app.services import question_service
from app.config import load_config
from app.logger import log

SESSIONS_FILE = "sessions.json"


def _get_sessions() -> list[dict]:
    return read_json(SESSIONS_FILE, default=[])


def _save_sessions(sessions: list[dict]) -> None:
    write_json(SESSIONS_FILE, sessions)


def start_game(level: int, player_name: str = "匿名玩家") -> dict:
    config = load_config()
    levels = config.get("levels", [])
    level_config = next((lv for lv in levels if lv["id"] == level), None)
    if not level_config:
        raise ValueError(f"关卡 {level} 不存在")

    questions = question_service.get_questions_by_level(level)
    if not questions:
        raise ValueError(f"关卡 {level} 暂无题目，请先添加题目")

    max_q = config.get("max_questions_per_level", 5)
    selected = random.sample(questions, min(len(questions), max_q))

    session = {
        "id": str(uuid.uuid4()),
        "player_name": player_name,
        "level": level,
        "level_config": level_config,
        "questions": selected,
        "current_index": 0,
        "start_time": time.time(),
        "answers": [],
        "status": "playing",
        "score": 0,
        "combo_streak": 0,
    }

    sessions = _get_sessions()
    sessions.append(session)
    _save_sessions(sessions)
    log("info", "game_service", f"Game started: {session['id']} for level {level}")

    return {
        "session_id": session["id"],
        "level": level_config,
        "total_questions": len(selected),
        "current_question": _format_question(selected[0]),
    }


def submit_answer(session_id: str, typed_content: str) -> dict:
    sessions = _get_sessions()
    session = next((s for s in sessions if s["id"] == session_id), None)
    if not session:
        raise ValueError("游戏会话不存在")
    if session["status"] != "playing":
        raise ValueError("游戏已结束")

    current_q = session["questions"][session["current_index"]]
    answer_time = time.time()
    elapsed = answer_time - session["start_time"]

    expected = current_q["content"]
    result = _judge_input(expected, typed_content)

    config = load_config()
    scoring = config.get("scoring", {})

    combo_threshold = 0.8
    if result["accuracy"] >= combo_threshold:
        session["combo_streak"] = session.get("combo_streak", 0) + 1
    else:
        session["combo_streak"] = 0

    score = _calculate_score(result, scoring, session["combo_streak"])
    session["score"] += score

    answer_record = {
        "question_id": current_q["id"],
        "expected": expected,
        "typed": typed_content,
        "accuracy": result["accuracy"],
        "correct_chars": result["correct_chars"],
        "total_chars": result["total_chars"],
        "time_spent": elapsed,
        "score": score,
        "combo_streak": session["combo_streak"],
    }
    session["answers"].append(answer_record)

    session["current_index"] += 1
    is_finished = session["current_index"] >= len(session["questions"])

    time_limit = session["level_config"].get("time_limit", 60)
    if elapsed > time_limit:
        is_finished = True
        session["status"] = "timeout"

    if is_finished and session["status"] == "playing":
        session["status"] = "completed"

    _save_sessions(sessions)

    response = {
        "result": result,
        "score": score,
        "total_score": session["score"],
        "combo_streak": session["combo_streak"],
        "is_finished": is_finished,
        "status": session["status"],
    }

    if not is_finished:
        next_q = session["questions"][session["current_index"]]
        response["next_question"] = _format_question(next_q)
        session["start_time"] = time.time()
        _save_sessions(sessions)

    return response


def finish_game(session_id: str) -> dict:
    sessions = _get_sessions()
    session = next((s for s in sessions if s["id"] == session_id), None)
    if not session:
        raise ValueError("游戏会话不存在")

    if session["status"] == "playing":
        session["status"] = "completed"
        _save_sessions(sessions)

    total_chars = sum(a.get("total_chars", 0) for a in session["answers"])
    correct_chars = sum(a.get("correct_chars", 0) for a in session["answers"])
    total_time = sum(a.get("time_spent", 0) for a in session["answers"])
    accuracy = correct_chars / total_chars if total_chars > 0 else 0
    speed = (correct_chars / total_time * 60) if total_time > 0 else 0

    level_config = session["level_config"]
    passed = (
        accuracy >= level_config.get("min_accuracy", 0)
        and speed >= level_config.get("min_speed", 0)
    )

    summary = {
        "session_id": session_id,
        "player_name": session["player_name"],
        "level": session["level"],
        "status": session["status"],
        "total_score": session["score"],
        "total_chars": total_chars,
        "correct_chars": correct_chars,
        "accuracy": round(accuracy, 4),
        "speed_cpm": round(speed, 2),
        "total_time": round(total_time, 2),
        "passed": passed,
        "answers": session["answers"],
    }

    log("info", "game_service", f"Game finished: {session_id}, passed={passed}")
    return summary


def get_session(session_id: str) -> dict | None:
    sessions = _get_sessions()
    return next((s for s in sessions if s["id"] == session_id), None)


def _format_question(q: dict) -> dict:
    return {
        "id": q["id"],
        "content": q["content"],
        "language": q.get("language", "python"),
        "category": q.get("category", "general"),
    }


def _judge_input(expected: str, typed: str) -> dict:
    if not typed:
        return {"accuracy": 0, "correct_chars": 0, "total_chars": len(expected), "errors": []}

    total = len(expected)
    correct = 0
    errors = []

    for i, (e_char, t_char) in enumerate(zip(expected, typed)):
        if e_char == t_char:
            correct += 1
        else:
            errors.append({"pos": i, "expected": e_char, "actual": t_char})

    len_diff = abs(len(expected) - len(typed))
    if len(typed) > len(expected):
        errors.append({"pos": len(expected), "type": "extra", "count": len(typed) - len(expected)})
    elif len(typed) < len(expected):
        errors.append({"pos": len(typed), "type": "missing", "count": len(expected) - len(typed)})

    accuracy = correct / total if total > 0 else 0

    return {
        "accuracy": round(accuracy, 4),
        "correct_chars": correct,
        "total_chars": total,
        "typed_length": len(typed),
        "errors": errors,
    }


def _calculate_score(result: dict, scoring: dict, combo_streak: int = 0) -> int:
    base = result["correct_chars"] * scoring.get("base_score_per_char", 10)
    accuracy = result["accuracy"]
    if accuracy >= 0.95:
        base = int(base * scoring.get("accuracy_bonus_multiplier", 2.0))
    elif accuracy >= 0.8:
        base = int(base * scoring.get("speed_bonus_multiplier", 1.5))
    if combo_streak >= 2:
        base += scoring.get("combo_bonus", 50) * (combo_streak - 1)
    return base
