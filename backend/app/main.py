from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import questions, game, records, system
from app.logger import log

app = FastAPI(title="CodeType Rush", version="1.0.0", description="编程打字测速闯关小游戏")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(questions.router)
app.include_router(game.router)
app.include_router(records.router)
app.include_router(system.router)


@app.on_event("startup")
def startup():
    log("info", "main", "CodeType Rush backend started")


@app.get("/")
def root():
    return {"message": "CodeType Rush API", "docs": "/docs"}
