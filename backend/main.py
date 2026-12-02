from fastapi import FastAPI, WebSocket
from pydantic import BaseModel
from config.database import Session, engine, Base
from models.users import User as UserModel
from models.songs import Song as SongModel
from models.voices import Voice as VoiceModel
app = FastAPI()

Base.metadata.create_all(bind=engine)

@app.get('/')
async def read_root():
    return {"": ""}