from config.database import Session, engine, Base
from pydantic import BaseModel
from sqlalchemy import select
from fastapi import File
from models.users import User as UserModel
from models.songs import Song as SongModel
from models.voices import Voice as VoiceModel

class Song(BaseModel):
    name: str
    author: str

async def _create_song_(song: Song):
    db = Session()
    
    stmt = select(SongModel).where(SongModel.name == song.name)
    result = db.scalar(stmt)
    
    if result != None:
        db.close()
        return -100
    
    new_song = SongModel(**song.model_dump())
    db.add(new_song)
    db.flush()
    song_id = new_song.id

    db.commit()
    
    db.close()
    return song_id