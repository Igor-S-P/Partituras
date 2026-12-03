import os
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from botocore.exceptions import ClientError
from config.s3 import get_s3_client

router = APIRouter(prefix="/files", tags=["S3"])
BUCKET_NAME = os.getenv("S3_BUCKET_NAME")


@router.post("/upload", status_code=201)
def upload_file(
    file: UploadFile = File(...),
    s3_client = Depends(get_s3_client),
):
    if not BUCKET_NAME:
        raise HTTPException(status_code=500, detail="S3_BUCKET_NAME no está configurado")

    try:
        s3_client.upload_fileobj(
            file.file,
            BUCKET_NAME,
            file.filename,
            ExtraArgs={"ContentType": file.content_type}
        )
        return {"message": f"Archivo '{file.filename}' subido con éxito"}
    except ClientError as e:
        raise HTTPException(status_code=500, detail=str(e))
        