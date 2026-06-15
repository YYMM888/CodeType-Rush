from fastapi import APIRouter, HTTPException

from app.models.schemas import QuestionCreate, QuestionUpdate, ApiResponse
from app.services import question_service

router = APIRouter(prefix="/api/questions", tags=["题库管理"])


@router.get("", response_model=ApiResponse)
def list_questions(level: int | None = None):
    if level is not None:
        data = question_service.get_questions_by_level(level)
    else:
        data = question_service.get_all_questions()
    return ApiResponse(success=True, data=data)


@router.get("/count", response_model=ApiResponse)
def question_count():
    data = question_service.get_question_count()
    return ApiResponse(success=True, data=data)


@router.get("/{question_id}", response_model=ApiResponse)
def get_question(question_id: str):
    q = question_service.get_question_by_id(question_id)
    if not q:
        raise HTTPException(status_code=404, detail="题目不存在")
    return ApiResponse(success=True, data=q)


@router.post("", response_model=ApiResponse)
def create_question(body: QuestionCreate):
    try:
        q = question_service.add_question(
            content=body.content,
            level=body.level,
            language=body.language,
            category=body.category,
        )
        return ApiResponse(success=True, message="添加成功", data=q)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{question_id}", response_model=ApiResponse)
def update_question(question_id: str, body: QuestionUpdate):
    try:
        q = question_service.update_question(
            question_id=question_id,
            content=body.content,
            level=body.level,
            language=body.language,
            category=body.category,
        )
        if not q:
            raise HTTPException(status_code=404, detail="题目不存在")
        return ApiResponse(success=True, message="更新成功", data=q)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{question_id}", response_model=ApiResponse)
def delete_question(question_id: str):
    ok = question_service.delete_question(question_id)
    if not ok:
        raise HTTPException(status_code=404, detail="题目不存在")
    return ApiResponse(success=True, message="删除成功")
