"""Reference data seeding utilities.

This module only seeds reference tables. It intentionally does not seed
transactional demo data such as cost records, forecasts, anomalies,
recommendations, or optimization opportunities.
"""

import logging
import re
from typing import Any

from sqlalchemy import Table

from app.database.connection import Base, SessionLocal


logger = logging.getLogger("finops")


REFERENCE_DATA = {
    "providers": [
        {"name": "AWS", "code": "aws", "description": "Amazon Web Services"},
        {"name": "Azure", "code": "azure", "description": "Microsoft Azure"},
        {"name": "GCP", "code": "gcp", "description": "Google Cloud Platform"},
    ],
    "regions": [
        {"name": "us-east-1", "code": "us-east-1", "display_name": "US East (N. Virginia)"},
        {"name": "eu-west-1", "code": "eu-west-1", "display_name": "EU West (Ireland)"},
    ],
    "services": [
        {"name": "Compute", "code": "compute"},
        {"name": "Storage", "code": "storage"},
        {"name": "Database", "code": "database"},
    ],
    "teams": [
        {"name": "Platform Engineering", "code": "platform-eng"},
        {"name": "Finance Operations", "code": "finops"},
    ],
    "business_units": [
        {"name": "Engineering", "code": "engineering"},
        {"name": "Finance", "code": "finance"},
    ],
    "environments": [
        {"name": "Development", "code": "dev"},
        {"name": "Production", "code": "prod"},
    ],
}


def _slugify(value: str) -> str:
    value = re.sub(r"[^a-zA-Z0-9]+", "-", value.lower()).strip("-")
    return value or "item"


def _build_row(table: Table, seed: dict[str, Any]) -> dict[str, Any]:
    column_names = {column.name for column in table.columns}
    row: dict[str, Any] = {}

    for key, value in seed.items():
        if key in column_names:
            row[key] = value

    if "name" in column_names and "name" not in row:
        row["name"] = seed.get("name", "Unknown")

    if "code" in column_names and "code" not in row:
        row["code"] = seed.get("code") or _slugify(str(row.get("name", "unknown")))

    if "display_name" in column_names and "display_name" not in row:
        row["display_name"] = row.get("name")

    if "description" in column_names and "description" not in row:
        row["description"] = f"{row.get('name')} reference data"

    if "is_active" in column_names and "is_active" not in row:
        row["is_active"] = True

    return row


def seed_reference_data() -> None:
    """Seed only reference tables."""
    db = SessionLocal()
    try:
        for table_name, seeds in REFERENCE_DATA.items():
            table = Base.metadata.tables.get(table_name)
            if table is None:
                logger.debug("Skipping reference seeding for missing table: %s", table_name)
                continue

            if db.execute(table.select()).fetchone():
                continue

            rows = [_build_row(table, seed) for seed in seeds]
            if rows:
                db.execute(table.insert(), rows)

        db.commit()
        logger.info("Reference data seeded")
    except Exception:
        db.rollback()
        logger.exception("Reference data seeding failed")
        raise
    finally:
        db.close()


def seed_database() -> None:
    """Compatibility wrapper for legacy callers."""
    seed_reference_data()
