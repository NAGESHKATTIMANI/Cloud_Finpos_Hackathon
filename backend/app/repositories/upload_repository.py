from sqlalchemy.orm import Session
from app.database.models import CloudCostRecord

class UploadRepository:
    def __init__(self, db: Session):
        self.db = db

    def bulk_insert(self, records: list[dict]) -> int:
        try:
            self.db.bulk_insert_mappings(CloudCostRecord, records)
            self.db.commit()
            return len(records)
        except Exception:
            self.db.rollback()
            raise