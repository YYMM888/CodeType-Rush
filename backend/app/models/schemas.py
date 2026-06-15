from pydantic import BaseModel, Field


class QuestionCreate(BaseModel):
    content: str = Field(..., min_length=1, description="题目代码内容")
    level: int = Field(..., ge=1, le=5, description="关卡等级1-5")
    language: str = Field(default="python", description="编程语言")
    category: str = Field(default="general", description="题目分类")


class QuestionUpdate(BaseModel):
    content: str | None = Field(default=None, min_length=1)
    level: int | None = Field(default=None, ge=1, le=5)
    language: str | None = None
    category: str | None = None


class GameStart(BaseModel):
    level: int = Field(..., ge=1, le=5, description="关卡等级")
    player_name: str = Field(default="匿名玩家", min_length=1, max_length=20)


class AnswerSubmit(BaseModel):
    session_id: str = Field(..., min_length=1)
    typed_content: str = Field(default="", description="玩家输入内容")


class GameFinish(BaseModel):
    session_id: str = Field(..., min_length=1)


class ApiResponse(BaseModel):
    success: bool
    message: str = ""
    data: dict | list | None = None
