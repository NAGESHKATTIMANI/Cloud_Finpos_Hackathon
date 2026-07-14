from pydantic import BaseModel

class UploadResponse(BaseModel):
    success: bool
    rows_inserted: int
    message: str