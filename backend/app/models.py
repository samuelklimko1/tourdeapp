from sqlalchemy import Double, JSON, String
from sqlalchemy.orm import Mapped, mapped_column

from .extensions import db


class Product(db.Model):
    __tablename__: str = "product"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    cost: Mapped[int] = mapped_column(nullable=False)

    def to_dict(self) -> dict[str, object]:
        return {"id": self.id, "name": self.name, "cost": self.cost}


class Team(db.Model):
    __tablename__: str = "team"

    slug: Mapped[str] = mapped_column(String(50), primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    members: Mapped[list[str]] = mapped_column(JSON, nullable=False)


class Stop(db.Model):
    __tablename__: str = "stop"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    image_url: Mapped[str | None] = mapped_column(String(255))
    is_transfer: Mapped[bool] = mapped_column(default=False)
    x: Mapped[float | None] = mapped_column(Double)
    y: Mapped[float | None] = mapped_column(Double)
    wheelchair_accessible: Mapped[bool] = mapped_column(nullable=False)
    has_shelter: Mapped[bool] = mapped_column(nullable=False)
    has_bench: Mapped[bool] = mapped_column(default=False)
    has_ticket_machine: Mapped[bool] = mapped_column(nullable=False)
    has_display: Mapped[bool] = mapped_column(default=False)
