"""Cost aggregation repository — monthly totals, trends, breakdowns."""

from datetime import date, timedelta
from decimal import Decimal
from sqlalchemy import func
from app.database.models import CloudCostRecord
from app.schemas.filters import GlobalFilters
from app.repositories.base import BaseRepository

class CostRepository(BaseRepository):
    """Dashboard cost queries over normalized ETL billing facts.

    The hackathon dataset is intentionally small, so querying the ETL fact
    table keeps the FastAPI read model compatible with the pipeline without
    adding a second ingestion path.
    """

    @staticmethod
    def _next_month(month: date) -> date:
        return date(month.year + (month.month == 12), 1 if month.month == 12 else month.month + 1, 1)

    def get_latest_month(self, filters: GlobalFilters) -> date | None:
        query = self.db.query(func.max(CloudCostRecord.usage_date))
        latest = self._apply_global_filters(query, filters, CloudCostRecord, CloudCostRecord.usage_date).scalar()
        return latest.replace(day=1) if latest else None
    def get_monthly_total(
        self,
        filters: GlobalFilters,
        target_month: date,
    ) -> Decimal:
        """Return total cost for the specified month."""

        next_month = self._next_month(target_month)

        query = (
            self.db.query(func.sum(CloudCostRecord.cost_amount))
            .filter(
                CloudCostRecord.usage_date >= target_month,
                CloudCostRecord.usage_date < next_month,
            )
        )

        query = self._apply_global_filters(
            query,
            filters,
            CloudCostRecord,
            date_column=CloudCostRecord.usage_date,
        )

        result = query.scalar()

        return Decimal(str(result or 0))



    def get_daily_trend(self, filters: GlobalFilters, days: int = 30) -> list[dict]:
        query = (
            self.db.query(
                CloudCostRecord.usage_date,
                func.sum(CloudCostRecord.cost_amount).label("daily_cost"),
            )
            .group_by(CloudCostRecord.usage_date)
        )

        query = self._apply_global_filters(
            query,
            filters,
            CloudCostRecord,
            date_column=CloudCostRecord.usage_date,
        )

        rows = (
            query.order_by(CloudCostRecord.usage_date.asc())
            .limit(days)
            .all()
        )

        return [
            {
                "date": row.usage_date.isoformat()
                if isinstance(row.usage_date, date)
                else str(row.usage_date),
                "value": float(row.daily_cost or 0),
            }
            for row in rows
        ]



    def get_weekly_trend(self, filters: GlobalFilters, weeks: int = 12) -> list[dict]:
        rows = self.get_daily_trend(filters, days=weeks * 7)
        grouped = {}
        for point in rows:
            dt = date.fromisoformat(point["date"])
            bucket = (dt - timedelta(days=dt.weekday())).strftime("%Y-%m-%d")
            grouped[bucket] = grouped.get(bucket, 0.0) + float(point["value"] or 0.0)

        return [{"date": key, "value": round(value, 2)} for key, value in sorted(grouped.items())]



    def get_monthly_trend(self, filters: GlobalFilters, months: int = 3) -> list[dict]:
        rows = self.get_daily_trend(filters, days=months * 30)
        grouped = {}
        for point in rows:
            dt = date.fromisoformat(point["date"])
            bucket = dt.strftime("%Y-%m")
            grouped[bucket] = grouped.get(bucket, 0.0) + float(point["value"] or 0.0)

        return [{"date": key, "value": round(value, 2)} for key, value in sorted(grouped.items())]



    def get_period_comparison(self, filters: GlobalFilters, period: str) -> dict:
        period = (period or "month").lower()
        window_days = {"day": 1, "week": 7, "month": 30}.get(period, 30)

        current = float(self.get_monthly_total(filters) or 0)

        if filters.date_from and filters.date_to:
            previous_end = filters.date_from - timedelta(days=1)
            previous_start = previous_end - timedelta(days=(filters.date_to - filters.date_from).days)
        else:
            previous_end = date.today() - timedelta(days=window_days)
            previous_start = previous_end - timedelta(days=window_days)

        previous_filters = filters.model_copy(
            update={"date_from": previous_start, "date_to": previous_end}
        )
        previous = float(self.get_monthly_total(previous_filters) or 0)

        return {
            "current": current,
            "previous": previous,
            "variance_pct": ((current - previous) / previous * 100) if previous else 0.0,
        }



    def get_trend_response(self, filters: GlobalFilters, days: int = 30) -> dict:
        if filters.date_from and filters.date_to:
            span_days = max(1, (filters.date_to - filters.date_from).days + 1)
        else:
            span_days = days

        if span_days <= 14:
            period = "daily"
            points = self.get_daily_trend(filters, days=span_days)
        elif span_days <= 90:
            period = "weekly"
            points = self.get_weekly_trend(filters, weeks=max(1, span_days // 7))
        else:
            period = "monthly"
            points = self.get_monthly_trend(filters, months=max(1, span_days // 30))

        comparison = self.get_period_comparison(filters, period)
        return {
            "current": comparison["current"],
            "previous": comparison["previous"],
            "variance_pct": comparison["variance_pct"],
            "points": points,
            "period": period,
        }
    


    def get_provider_breakdown(self, filters: GlobalFilters) -> list[dict]:
        """Cost breakdown by provider."""
        query = (
            self.db.query(
                CloudCostRecord.provider,
                func.sum(CloudCostRecord.cost_amount).label("total_cost"),
            )
            .group_by(CloudCostRecord.provider)
            .order_by(func.sum(CloudCostRecord.cost_amount).desc())
        )
        query = self._apply_global_filters(query, filters, CloudCostRecord, date_column=CloudCostRecord.usage_date)
        return [
            {"provider": row.provider, "cost": float(row.total_cost or 0)}
            for row in query.all()
        ]

        

    def get_team_breakdown(self, filters: GlobalFilters) -> list[dict]:
        """Cost breakdown by team."""
        query = (
            self.db.query(
                CloudCostRecord.team_name,
                func.sum(CloudCostRecord.cost_amount).label("total_cost"),
            )
            .group_by(CloudCostRecord.team_name)
            .order_by(func.sum(CloudCostRecord.cost_amount).desc())
        )
        query = self._apply_global_filters(query, filters, CloudCostRecord, date_column=CloudCostRecord.usage_date)
        return [
            {"team_id": row.team_name, "team_name": row.team_name, "cost": float(row.total_cost or 0)}
            for row in query.all()
        ]

    def get_team_monthly_trend(self, team_id: str, filters: GlobalFilters) -> list[dict]:
        """Monthly cost trend for a specific team."""
        query = (
            self.db.query(
                CloudCostRecord.usage_date,
                func.sum(CloudCostRecord.cost_amount).label("total_cost"),
            )
            .filter(CloudCostRecord.team_name == team_id)
            .group_by(CloudCostRecord.usage_date)
            .order_by(CloudCostRecord.usage_date.asc())
        )
        query = self._apply_global_filters(query, filters, CloudCostRecord, date_column=CloudCostRecord.usage_date)
        return [
            {"month": row.usage_date.strftime("%b"), "cost": float(row.total_cost or 0)}
            for row in query.all()
        ]

    def get_team_provider_breakdown(self, team_id: str, filters: GlobalFilters) -> list[dict]:
        """Provider breakdown for a specific team."""
        query = (
            self.db.query(
                CloudCostRecord.provider,
                func.sum(CloudCostRecord.cost_amount).label("total_cost"),
            )
            .filter(CloudCostRecord.team_name == team_id)
            .group_by(CloudCostRecord.provider)
            .order_by(func.sum(CloudCostRecord.cost_amount).desc())
        )
        query = self._apply_global_filters(query, filters, CloudCostRecord, date_column=CloudCostRecord.usage_date)
        return [
            {"provider": row.provider, "cost": float(row.total_cost or 0)}
            for row in query.all()
        ]

