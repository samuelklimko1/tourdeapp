import csv
from pathlib import Path

from sqlalchemy import String
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Mapped, mapped_column

from .extensions import db
from .models import Stop

SEED_NAME = "stops.csv"
SOURCE_PATH = Path(__file__).resolve().parents[1] / "data" / SEED_NAME
CSV_BOOLEANS = {"true": True, "false": False}
BOOLEAN_FIELDS = (
    "is_transfer",
    "wheelchair_accessible",
    "has_shelter",
    "has_bench",
    "has_ticket_machine",
    "has_display",
)


class AppliedSeed(db.Model):
    __tablename__: str = "applied_seed"

    name: Mapped[str] = mapped_column(String(100), primary_key=True)


def seed_stops() -> None:
    if db.session.get(AppliedSeed, SEED_NAME) is not None:
        return

    db.session.add(AppliedSeed(name=SEED_NAME))
    try:
        db.session.flush()
    except IntegrityError:
        db.session.rollback()
        if db.session.get(AppliedSeed, SEED_NAME) is None:
            raise
        return

    with SOURCE_PATH.open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            filename = row["name"].lower().replace(" ", "-") + ".png"
            db.session.add(
                Stop(
                    id=int(row["id"]),
                    name=row["name"],
                    image_url=row["image_url"] or f"/stop-images/{filename}",
                    x=float(row["x"]),
                    y=float(row["y"]),
                    **{field: CSV_BOOLEANS[row[field]] for field in BOOLEAN_FIELDS},
                )
            )

    db.session.commit()
