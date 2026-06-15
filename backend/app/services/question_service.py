import uuid
from app.services.file_service import read_json, write_json, read_modify_write
from app.logger import log

QUESTIONS_FILE = "questions.json"


def get_all_questions() -> list[dict]:
    return read_json(QUESTIONS_FILE, default=[])


def get_questions_by_level(level: int) -> list[dict]:
    questions = get_all_questions()
    return [q for q in questions if q.get("level") == level]


def get_question_by_id(question_id: str) -> dict | None:
    questions = get_all_questions()
    for q in questions:
        if q.get("id") == question_id:
            return q
    return None


def add_question(content: str, level: int, language: str = "python", category: str = "general") -> dict:
    if not content or not content.strip():
        raise ValueError("题目内容不能为空")
    if level < 1 or level > 5:
        raise ValueError("关卡等级必须在1-5之间")

    question = {
        "id": str(uuid.uuid4()),
        "content": content.strip(),
        "level": level,
        "language": language,
        "category": category,
    }

    def modifier(questions):
        questions.append(question)
        return questions

    read_modify_write(QUESTIONS_FILE, modifier, default=[])
    log("info", "question_service", f"Added question: {question['id']}")
    return question


def update_question(question_id: str, content: str | None = None, level: int | None = None,
                    language: str | None = None, category: str | None = None) -> dict | None:
    if content is not None and not content.strip():
        raise ValueError("题目内容不能为空")
    if level is not None and (level < 1 or level > 5):
        raise ValueError("关卡等级必须在1-5之间")

    result = [None]

    def modifier(questions):
        for q in questions:
            if q.get("id") == question_id:
                if content is not None:
                    q["content"] = content.strip()
                if level is not None:
                    q["level"] = level
                if language is not None:
                    q["language"] = language
                if category is not None:
                    q["category"] = category
                result[0] = q
                break
        return questions

    read_modify_write(QUESTIONS_FILE, modifier, default=[])
    if result[0]:
        log("info", "question_service", f"Updated question: {question_id}")
    return result[0]


def delete_question(question_id: str) -> bool:
    deleted = [False]

    def modifier(questions):
        original_len = len(questions)
        filtered = [q for q in questions if q.get("id") != question_id]
        deleted[0] = len(filtered) < original_len
        return filtered

    read_modify_write(QUESTIONS_FILE, modifier, default=[])
    if deleted[0]:
        log("info", "question_service", f"Deleted question: {question_id}")
    return deleted[0]


def get_question_count() -> dict:
    questions = get_all_questions()
    counts = {"total": len(questions)}
    for level in range(1, 6):
        counts[f"level_{level}"] = len([q for q in questions if q.get("level") == level])
    return counts
