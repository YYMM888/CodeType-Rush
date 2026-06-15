from fastapi import APIRouter, HTTPException

from app.models.schemas import GameStart, AnswerSubmit, GameFinish, ApiResponse
from app.services import game_service, record_service

router = APIRouter(prefix="/api/game", tags=["游戏"])


@router.post("/start", response_model=ApiResponse)
def start_game(body: GameStart):
    try:
        data = game_service.start_game(level=body.level, player_name=body.player_name)
        return ApiResponse(success=True, message="游戏开始", data=data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/submit", response_model=ApiResponse)
def submit_answer(body: AnswerSubmit):
    try:
        data = game_service.submit_answer(
            session_id=body.session_id, typed_content=body.typed_content
        )
        return ApiResponse(success=True, data=data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/finish", response_model=ApiResponse)
def finish_game(body: GameFinish):
    try:
        summary = game_service.finish_game(session_id=body.session_id)
        record_service.save_record(summary)
        return ApiResponse(success=True, message="游戏结束", data=summary)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/session/{session_id}", response_model=ApiResponse)
def get_session(session_id: str):
    session = game_service.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")
    return ApiResponse(success=True, data=session)
