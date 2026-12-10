import io
import os
from pathlib import Path
from starlette.datastructures import Headers
from config.database import Session, engine, Base
from pydantic import BaseModel
from sqlalchemy import select
from fastapi import File, UploadFile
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
            db.close()
            return result.path
        else:
            db.close()
            return None
    except:
        return None

async def _backup_database_():
    sqlite_file_name = "../database.sqlite"
    base_dir = Path(__file__).resolve().parent.parent
    archivo = (base_dir / sqlite_file_name).resolve()

    # 1. Leer en binario (read_bytes), NUNCA read_text en un .sqlite
    contenido_bytes = archivo.read_bytes()

    # 2. Envolver los bytes en memoria (BytesIO) para que no quede un archivo abierto bloqueando la BD
    archivo_en_memoria = io.BytesIO(contenido_bytes)

    # 3. Devolver el UploadFile listo para S3
    return UploadFile(
        file=archivo_en_memoria,
        filename=archivo.name,
        size=len(contenido_bytes),
        headers=Headers({"content-type": "application/x-sqlite3"}),
    )