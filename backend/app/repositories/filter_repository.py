"""Filter metadata sourced from the same ETL facts as dashboard totals."""

from sqlalchemy import func

from app.database.models import CloudCostRecord
from app.repositories.base import BaseRepository


class FilterRepository(BaseRepository):
    def _values(self, column) -> list[dict]:
        return [{"id": value, "name": value} for (value,) in self.db.query(column).filter(column.isnot(None)).distinct().order_by(column).all()]

    def get_teams(self) -> list[dict]:
        return self._values(CloudCostRecord.team_name)

    def get_providers(self) -> list[dict]:
        return [{"id": value, "name": value, "code": value} for (value,) in self.db.query(CloudCostRecord.provider).distinct().order_by(CloudCostRecord.provider).all()]

    def get_services(self) -> list[dict]:
        return [{"id": value, "name": value, "code": value} for (value,) in self.db.query(CloudCostRecord.service_name).distinct().order_by(CloudCostRecord.service_name).all()]

    def get_environments(self) -> list[dict]:
        return [{"id": value, "name": value, "code": value} for (value,) in self.db.query(CloudCostRecord.environment).distinct().order_by(CloudCostRecord.environment).all()]

    def get_regions(self) -> list[dict]:
        return [{"id": value, "name": value, "code": value} for (value,) in self.db.query(CloudCostRecord.region).filter(CloudCostRecord.region.isnot(None)).distinct().order_by(CloudCostRecord.region).all()]

    def get_applications(self) -> list[dict]:
        return self._values(CloudCostRecord.application_name)

    def get_date_range(self) -> dict:
        min_date, max_date = self.db.query(func.min(CloudCostRecord.usage_date), func.max(CloudCostRecord.usage_date)).one()
        return {"min_date": str(min_date) if min_date else None, "max_date": str(max_date) if max_date else None}
