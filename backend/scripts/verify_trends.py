from datetime import date, timedelta

from app.database.connection import SessionLocal
from app.repositories.cost_repository import CostRepository
from app.schemas.filters import GlobalFilters


def verify_trends():
    db = SessionLocal()
    try:
        repo = CostRepository(db)

        filters = GlobalFilters(
            date_from=date.today() - timedelta(days=30),
            date_to=date.today(),
        )

        trend = repo.get_daily_trend(filters, days=30)
        assert len(trend) >= 30, "Insufficient historical data"

        comparison = repo.get_period_comparison(filters, "month")
        assert isinstance(comparison["variance_pct"], float)

        print("Trend verification passed.")
    finally:
        db.close()


if __name__ == "__main__":
    verify_trends()