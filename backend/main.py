from fastapi import FastAPI, WebSocket
from pydantic import BaseModel
from config.database import Session, engine, Base
from models.users import User as UserModel
from models.songs import Song as SongModel
from models.voices import Voice as VoiceModel

from src.routers.users import router as user_router
from src.routers.files import router as files_router
app = FastAPI()

Base.metadata.create_all(bind=engine)

app.include_router(files_router)

app.include_router(
    user_router,
    prefix="/users",
    tags=["Users"]
)

@app.get('/')
async def read_root():
    return {"": ""}