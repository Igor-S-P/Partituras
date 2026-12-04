from config.database import Session, engine, Base
from pydantic import BaseModel
from sqlalchemy import select
from fastapi import File
from rapidfuzz import fuzz, process, utils
from models.users import User as UserModel
from models.songs import Song as SongModel
from models.voices import Voice as VoiceModel

class Song(BaseModel):
    name: str
    author: str

class Voice(BaseModel):
    voice_name: str
    path: str

async def _list_songs_():
    db = Session()

    stmt = select(SongModel.id, SongModel.name)
    result = db.execute(stmt).mappings().all()
    lista_nombres = [dict(fila) for fila in result]

    db.close()

    return lista_nombres

async def _find_song_by_voice_name_(voice_name: str):
    lista_nombres = await _list_songs_()
    
    def extraer_nombre(item):
        # Si viene de lista_nombres es un dict; si es la búsqueda, es un str
        texto = item["name"] if isinstance(item, dict) else item
        return utils.default_process(texto)
    
    result = process.extractOne(
        voice_name,
        lista_nombres,
        processor=extraer_nombre,
        scorer=fuzz.WRatio,
        score_cutoff=80
    )

    return result[0]["id"] if result is not None else -1

async def _create_song_(song: Song):
    db = Session()
    
    stmt = select(SongModel).where(SongModel.name == song.name)
    result = db.scalar(stmt)
    
    if result != None:
        db.close()
        return -1
    
    new_song = SongModel(**song.model_dump())
    db.add(new_song)
    db.flush()
    song_id = new_song.id

    db.commit()
    
    db.close()
    return song_id

async def _create_voice_(voice: Voice):
    db = Session()

    song_id = await _find_song_by_voice_name_(voice.voice_name)

    # Por ahora esto no sube la voz si no existe la cancion
    if song_id == None:
        db.close()
        return -1

    new_voice = VoiceModel(**voice.model_dump(), song_id=song_id)
    db.add(new_voice)
    db.flush()
    voice_id = new_voice.id

    db.commit()
    db.close()

    return voice_id

async def _change_path_voice_(voiceId: int):
    db = Session()
    # NO EJECUTA YA ESTO, DA ERROR
    stmt = select(VoiceModel).filter_by(id=voiceId)

    result = db.scalar(stmt) 
    print(str(result.path) + str(voiceId))
    try:
        if result:
            result.path += str(voiceId)
            db.flush()
            db.commit()
            print(result.path)
            return result.path
        else:
            return None
        db.close()
    except:
        return None