from fastapi import APIRouter, Query

from app.models.schemas import ApiResponse
from app.services import record_service

router = APIRouter(prefix="/api/records", tags=["成绩记录"])


@router.get("", response_model=ApiResponse)
def list_records(player_name: str | None = None, level: int | None = None):
    if player_name:
        data = record_service.get_records_by_player(player_name)
    elif level is not None:
        data = record_service.get_records_by_level(level)
    else:
        data = record_service.get_all_records()
    return ApiResponse(success=True, data=data)


@router.get("/leaderboard", response_model=ApiResponse)
def leaderboard(level: int | None = None, limit: int = Query(default=10, ge=1, le=100)):
    data = record_service.get_leaderboard(level=level, limit=limit)
    return ApiResponse(success=True, data=data)


@router.delete("", response_model=ApiResponse)
def clear_all_records():
    record_service.clear_records()
    return ApiResponse(success=True, message="记录已清空")
