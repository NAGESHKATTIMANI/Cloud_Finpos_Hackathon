"""Overview service — orchestrates the executive dashboard data."""

from datetime import date

from app.config.settings import settings
from app.repositories.cost_repository import CostRepository
from app.repositories.optimization_repository import OptimizationRepository
from app.schemas.cost import BreakdownItem, OverviewData, TrendPoint
from app.schemas.filters import GlobalFilters


# Colors for consistent provider / team rendering
PROVIDER_COLORS = {"AWS": "#f59e0b", "Azure": "#3b82f6", "GCP": "#34a853"}
TEAM_COLORS = ["#7c3aed", "#14b8a6", "#ec4899", "#3b82f6", "#f59e0b", "#ef4444", "#06b6d4"]


class OverviewService:
    """Assembles executive overview from cost + optimization repositories."""

    def __init__(self, cost_repo: CostRepository, opt_repo: OptimizationRepository):
        self.cost_repo = cost_repo
        self.opt_repo = opt_repo

    def get_overview(self, filters: GlobalFilters) -> OverviewData:
        if filters.date_to:
            current_month = filters.date_to.replace(day=1)
        else:
            current_month = self.cost_repo.get_latest_month(filters) or date.today().replace(day=1)
            
        if current_month.month == 1:
            previous_month = date(current_month.year - 1, 12, 1)
        else:
            previous_month = date(current_month.year, current_month.month - 1, 1)

        current_cost = float(self.cost_repo.get_monthly_total(filters, current_month))
        previous_cost = float(self.cost_repo.get_monthly_total(filters, previous_month))
        variance = (
            round((current_cost - previous_cost) / previous_cost * 100, 1)
            if previous_cost > 0
            else 0
        )

        # Monthly trend
        trend_raw = self.cost_repo.get_monthly_trend(filters, months=6)
        trend_points = []
        for i, t in enumerate(trend_raw):
            prev = trend_raw[i - 1]["cost"] if i > 0 else None
            trend_points.append(
                TrendPoint(
                    label=t["month"],
                    cost=t["cost"],
                    previous=round(prev, 0) if prev is not None else None,
                )
            )

        # Provider breakdown
        prov_raw = self.cost_repo.get_provider_breakdown(filters)
        total_prov = sum(p["cost"] for p in prov_raw) or 1
        provider_breakdown = []
        for i, p in enumerate(prov_raw):
            provider_breakdown.append(
                BreakdownItem(
                    name=p["provider"],
                    value=p["cost"],
                    change=0,
                    color=PROVIDER_COLORS.get(p["provider"], "#6b7280"),
                    pct=round(p["cost"] / total_prov * 100, 1),
                )
            )

        # Team breakdown
        team_raw = self.cost_repo.get_team_breakdown(filters)
        total_team = sum(t["cost"] for t in team_raw) or 1
        team_breakdown = []
        for i, t in enumerate(team_raw):
            team_breakdown.append(
                BreakdownItem(
                    name=t["team_name"],
                    value=t["cost"],
                    change=0,
                    color=TEAM_COLORS[i % len(TEAM_COLORS)],
                    pct=round(t["cost"] / total_team * 100, 1),
                )
            )

        # Optimization summary
        opt_summary = self.opt_repo.get_summary()

        # Fixture-only budget keeps the standalone SQLite demo realistic. Real
        # ETL-backed deployments return no budget until a budget source exists.
        budget_total = 280000 if settings.DEMO_MODE else 0
        budget_used_pct = round(current_cost / budget_total * 100, 1) if budget_total else 0

        return OverviewData(
            current_month_cost=current_cost,
            previous_month_cost=previous_cost,
            variance_pct=variance,
            forecast_cost=current_cost,
            budget_total=budget_total,
            budget_used_pct=budget_used_pct,
            budget_remaining=round(budget_total - current_cost, 2),
            potential_savings=opt_summary["total_potential_savings"],
            opportunity_count=opt_summary["open_count"],
            monthly_trend=trend_points,
            provider_breakdown=provider_breakdown,
            team_breakdown=team_breakdown,
            daily_burn_rate=round(current_cost / 30, 2),
        )
