from fastapi import APIRouter

from app.models.schemas import ApiResponse
from app.config import load_config, save_config
from app.logger import get_recent_logs, clear_logs

router = APIRouter(prefix="/api/system", tags=["系统"])


@router.get("/config", response_model=ApiResponse)
def get_config():
    return ApiResponse(success=True, data=load_config())


@router.put("/config", response_model=ApiResponse)
def update_config(body: dict):
    config = load_config()
    config.update(body)
    save_config(config)
    return ApiResponse(success=True, message="配置已更新", data=config)


@router.get("/logs", response_model=ApiResponse)
def get_logs(count: int = 100):
    logs = get_recent_logs(count)
    return ApiResponse(success=True, data=logs)


@router.delete("/logs", response_model=ApiResponse)
def delete_logs():
    clear_logs()
    return ApiResponse(success=True, message="日志已清空")


@router.get("/health", response_model=ApiResponse)
def health_check():
    return ApiResponse(success=True, message="服务正常运行")
