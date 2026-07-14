import calendar
import random
from datetime import date, timedelta
from decimal import Decimal

from app.database.connection import SessionLocal
from app.database.models import CloudCostRecord

from app.database.init_db import initialize_database

initialize_database()



SERVICE_WEIGHTS = {
    "Compute": 0.55,
    "Storage": 0.25,
    "Database": 0.15,
    "Network": 0.05,
}


def generate_90_day_records(base_records, start_date=None):
    """Expand existing demo rows into 90 days of realistic historical cost rows."""
    start_date = start_date or date.today() - timedelta(days=90)

    historical = []
    for day in range(90):
        record_date = start_date + timedelta(days=day)
        for base in base_records:
            variation = Decimal(random.uniform(0.85, 1.15))

            service_name = (
                base.get("service_name")
                or base.get("service")
                or base.get("resource_type")
                or "Compute"
            )
            service_weight = Decimal(str(SERVICE_WEIGHTS.get(service_name, 1.0)))

            if record_date.weekday() == 6:
                variation *= Decimal("0.95")

            _, last_day = calendar.monthrange(record_date.year, record_date.month)
            if record_date.day == last_day:
                variation *= Decimal("1.12")

            base_cost = Decimal(str(base.get("cost_amount", 0) or 0))
            new_record = dict(base)
            new_record["usage_date"] = record_date
            new_record["cost_amount"] = round(base_cost * variation * service_weight, 2)
            historical.append(new_record)

    return historical


def _row_to_dict(row):
    return {column.name: getattr(row, column.name) for column in row.__table__.columns}


def load_base_records(session):
    rows = session.query(CloudCostRecord).all()
    if rows:
        return [_row_to_dict(row) for row in rows]

    return [
        {
            "provider": "AWS",
            "team_name": "eng",
            "service_name": "Compute",
            "cost_amount": Decimal("12000"),
            "usage_date": date.today() - timedelta(days=1),
        }
    ]


def insert_generated_records(session=None, base_records=None, start_date=None):
    session = session or SessionLocal()
    try:
        base_records = base_records or load_base_records(session)
        generated_records = generate_90_day_records(base_records, start_date=start_date)

        for record in generated_records:
            payload = {
                col: record[col]
                for col in record
                if col in CloudCostRecord.__table__.columns.keys()
            }
            if "cost_amount" in payload and not isinstance(payload["cost_amount"], Decimal):
                payload["cost_amount"] = Decimal(str(payload["cost_amount"]))
            if "usage_date" not in payload:
                payload["usage_date"] = record["usage_date"]

            session.add(CloudCostRecord(**payload))

        session.commit()
        return generated_records
    finally:
        session.close()


if __name__ == "__main__":
    insert_generated_records()
    print("Generated 90 days of historical cost records.")