from fastapi import APIRouter, UploadFile, File, Depends
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.schemas.upload import UploadResponse
from app.services.upload_service import UploadService
from app.repositories.upload_repository import UploadRepository

router = APIRouter(tags=["upload"])

@router.post("", response_model=UploadResponse)
async def upload_file(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    if not file.filename.endswith('.csv'):
        raise HTTPException(
            status_code=400,
            detail="Only CSV files are accepted"
        )

    service = UploadService(UploadRepository(db))
    return service.process_upload(file)