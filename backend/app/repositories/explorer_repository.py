"""Application and resource summaries derived from ETL billing records."""

from sqlalchemy import func

from app.database.models import CloudCostRecord
from app.repositories.base import BaseRepository
from app.schemas.filters import GlobalFilters


class ExplorerRepository(BaseRepository):
    def list_applications(self, filters: GlobalFilters) -> list[dict]:
        query = self.db.query(
            CloudCostRecord.application_name,
            CloudCostRecord.team_name,
            func.sum(CloudCostRecord.cost_amount).label("cost_usd"),
        ).group_by(CloudCostRecord.application_name, CloudCostRecord.team_name).order_by(func.sum(CloudCostRecord.cost_amount).desc())
        query = self._apply_global_filters(query, filters, CloudCostRecord, CloudCostRecord.usage_date)
        return [{"id": row.application_name, "name": row.application_name, "team": row.team_name, "cost_usd": float(row.cost_usd or 0)} for row in query.all()]

    def list_resources(self, filters: GlobalFilters) -> list[dict]:
        query = self.db.query(
            CloudCostRecord.resource_id,
            CloudCostRecord.resource_name,
            CloudCostRecord.team_name,
            CloudCostRecord.provider,
            func.sum(CloudCostRecord.cost_amount).label("cost_usd"),
        ).group_by(CloudCostRecord.resource_id, CloudCostRecord.resource_name, CloudCostRecord.team_name, CloudCostRecord.provider).order_by(func.sum(CloudCostRecord.cost_amount).desc())
        query = self._apply_global_filters(query, filters, CloudCostRecord, CloudCostRecord.usage_date)
        return [{"id": row.resource_id or row.resource_name or "", "name": row.resource_name or row.resource_id or "Unallocated", "team": row.team_name, "provider": row.provider, "cost_usd": float(row.cost_usd or 0)} for row in query.all()]
