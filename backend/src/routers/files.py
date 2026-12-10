import os
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from src.services.files_service import _backup_database_, _create_song_, _change_path_voice_, _find_song_by_voice_name_, _create_voice_, Song, Voice
from botocore.exceptions import ClientError
from config.s3 import get_s3_client

router = APIRouter(prefix="/files", tags=["S3"])
BUCKET_NAME = os.getenv("S3_BUCKET_NAME")

@router.post("/uploadSong", status_code=201)
async def upload_song(
    file: UploadFile = File(...,media_type="application/pdf"),
    s3_client = Depends(get_s3_client),
):
    if not BUCKET_NAME:
        raise HTTPException(status_code=500, detail="S3_BUCKET_NAME no está configurado")

    fileName = file.filename

    songFile = Song(name=fileName, author="autor")
    
    song_id = await _create_song_(song=songFile)

    if song_id < 0:
        raise HTTPException(status_code=500, detail="No se ha podido subir la cancion a la DB")

    try:
        s3_client.upload_fileobj(
            file.file,
            BUCKET_NAME,
            "canciones/" + str(song_id),
            ExtraArgs={"ContentType": file.content_type}
        )
        return {"message": f"Archivo '{fileName}' subido con éxito"}
    except ClientError as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/uploadVoice")
async def upload_voice_existing_song(
    file: UploadFile = File(...,media_type="application/pdf"),
    s3_client = Depends(get_s3_client),
):
    fileName = file.filename

    song_id = await _find_song_by_voice_name_(fileName)
    print(song_id)
    if song_id < 0:
        raise HTTPException(status_code=500, detail="No existe la cancion en la DB")

    voice = Voice(voice_name=fileName, path=f"/canciones/{song_id}/")
    
    voice_id = await _create_voice_(voice)
    if voice_id < 0:
        raise HTTPException(status_code=500, detail="No se ha podido crear la voz en la DB")

    path = await _change_path_voice_(voiceId=voice_id)
    if path is None:
        raise HTTPException(status_code=500, detail="No se ha podido obtener la ruta de la voz")
    
    try:
        s3_client.upload_fileobj(
            file.file,
            BUCKET_NAME,
            path,
            ExtraArgs={"ContentType": file.content_type}
        )
        return {"message": f"Archivo '{fileName}' subido con éxito"}
    except ClientError as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/backupDB")
async def save_backup(
    s3_client = Depends(get_s3_client)
):

    file = await _backup_database_()
    
    try:
        s3_client.upload_fileobj(
            file.file,
            BUCKET_NAME,
            "backups/" + file.filename,
            ExtraArgs={"ContentType": file.content_type}
        )
        return {"message": f"Backup subido con exito"}
    except ClientError as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/loadBackup")
async def load_backup(
    s3_client = Depends(get_s3_client)
):
    key = "backups/database.sqlite"
    
    try:
        s3_client.download_file(
            Bucket=BUCKET_NAME,
            Key=key,
            Filename="database.sqlite"
        )
        return {"message": f"Backup descargada con exito"}
    except ClientError as e:
        raise HTTPException(status_code=500, detail=str(e))

