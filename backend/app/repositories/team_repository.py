"""Team dashboard queries sourced from normalized ETL cost records."""

from sqlalchemy import func

from app.database.models import CloudCostRecord
from app.repositories.base import BaseRepository
from app.schemas.filters import GlobalFilters


class TeamRepository(BaseRepository):
    """Queries team ownership and spend without multiplying aggregate rows."""

    def list_teams(self, filters: GlobalFilters) -> list[dict]:
        latest_query = self.db.query(func.max(CloudCostRecord.usage_date))
        latest_date = self._apply_global_filters(latest_query, filters, CloudCostRecord, CloudCostRecord.usage_date).scalar()
        if not latest_date:
            return []
        query = (
            self.db.query(
                CloudCostRecord.team_name,
                func.sum(CloudCostRecord.cost_amount).label("monthly_cost"),
                func.count(func.distinct(CloudCostRecord.resource_id)).label("resource_count"),
                func.count(func.distinct(CloudCostRecord.application_name)).label("application_count"),
            )
            .filter(CloudCostRecord.usage_date >= latest_date.replace(day=1))
            .filter(CloudCostRecord.usage_date <= latest_date)
            .group_by(CloudCostRecord.team_name)
            .order_by(func.sum(CloudCostRecord.cost_amount).desc())
        )
        query = self._apply_global_filters(query, filters, CloudCostRecord, CloudCostRecord.usage_date)
        return [
            {
                "team_id": row.team_name,
                "team_name": row.team_name,
                "business_unit": "",
                "monthly_cost_usd": float(row.monthly_cost or 0),
                "resource_count": row.resource_count or 0,
                "application_count": row.application_count or 0,
            }
            for row in query.all()
        ]

    def get_team_by_id(self, team_id: str) -> dict | None:
        exists = self.db.query(CloudCostRecord.cost_record_id).filter(CloudCostRecord.team_name == team_id).first()
        if not exists:
            return None
        return {"id": team_id, "name": team_id, "owner_email": "", "cost_center": "", "business_unit": ""}

    def get_team_applications(self, team_id: str) -> list[dict]:
        rows = (
            self.db.query(CloudCostRecord.application_name, func.sum(CloudCostRecord.cost_amount).label("cost_usd"))
            .filter(CloudCostRecord.team_name == team_id)
            .group_by(CloudCostRecord.application_name)
            .order_by(func.sum(CloudCostRecord.cost_amount).desc())
            .all()
        )
        return [{"id": row.application_name, "name": row.application_name, "cost_usd": float(row.cost_usd or 0)} for row in rows]

    def get_team_resources(self, team_id: str, limit: int = 10) -> list[dict]:
        rows = (
            self.db.query(
                CloudCostRecord.resource_id,
                CloudCostRecord.resource_name,
                func.sum(CloudCostRecord.cost_amount).label("cost_usd"),
            )
            .filter(CloudCostRecord.team_name == team_id)
            .group_by(CloudCostRecord.resource_id, CloudCostRecord.resource_name)
            .order_by(func.sum(CloudCostRecord.cost_amount).desc())
            .limit(limit)
            .all()
        )
        return [{"resource_id": row.resource_id or row.resource_name or "", "name": row.resource_name or row.resource_id or "Unallocated", "cost_usd": float(row.cost_usd or 0)} for row in rows]
