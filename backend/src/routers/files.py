import os
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from src.services.files_service import _create_song_, Song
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
