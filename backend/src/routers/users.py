from fastapi import APIRouter
from pydantic import BaseModel
from config.database import Session, engine, Base
from sqlalchemy import select
from models.users import User as UserModel
from models.songs import Song as SongModel
from models.voices import Voice as VoiceModel
router = APIRouter()

class User(BaseModel):
    name: str

@router.post("/")
async def create_user(user: User):
    db = Session()

    stmt = select(UserModel).where(UserModel.name == user.name)
    result = db.scalar(stmt)

    if result != None:
        db.close()
        return {"message": f"User {user.name} already exists"}

    new_user = UserModel(**user.model_dump())
    db.add(new_user)
    db.commit()
    db.close()
    return {"message": f"User {user.name} created"}

@router.delete("/")
async def delete_user(user: User):
    db = Session()
    stmt = select(UserModel).where(UserModel.name == user.name)
    result = db.scalar(stmt)
    
    if result != None:
        db.delete(result)
        db.commit()
        db.close()
        return {"message": f"User {user.name} deleted"}
    else:
        db.close()
        return {"message": f"User not found"}
    