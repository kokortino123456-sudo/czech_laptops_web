import sqlalchemy as sa
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from datetime import datetime, timezone


class Base(DeclarativeBase):
    pass


class Laptop(Base):
    __tablename__ = "laptops"

    id: Mapped[int] = mapped_column(primary_key=True)
    store: Mapped[str] = mapped_column(sa.String(50), index=True)
    url: Mapped[str] = mapped_column(sa.String(500), unique=True)
    name: Mapped[str] = mapped_column(sa.String(300))
    category: Mapped[str | None] = mapped_column(sa.String(30), nullable=True, index=True)
    price_czk: Mapped[int | None] = mapped_column(sa.Integer, nullable=True)
    price_original_czk: Mapped[int | None] = mapped_column(sa.Integer, nullable=True)
    cpu_manufacturer: Mapped[str | None] = mapped_column(sa.String(20), nullable=True)
    cpu_model: Mapped[str | None] = mapped_column(sa.String(100), nullable=True)
    gpu_manufacturer: Mapped[str | None] = mapped_column(sa.String(20), nullable=True)
    gpu_model: Mapped[str | None] = mapped_column(sa.String(100), nullable=True)
    ram_gb: Mapped[int | None] = mapped_column(sa.Integer, nullable=True)
    panel_type: Mapped[str | None] = mapped_column(sa.String(20), nullable=True)
    screen_size: Mapped[str | None] = mapped_column(sa.String(10), nullable=True)
    storage_gb: Mapped[int | None] = mapped_column(sa.Integer, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime, default=lambda: datetime.now(timezone.utc)
    )


class StoreStatus(Base):
    __tablename__ = "store_status"

    store: Mapped[str] = mapped_column(sa.String(50), primary_key=True)
    last_scraped: Mapped[datetime | None] = mapped_column(sa.DateTime, nullable=True)
    status: Mapped[str] = mapped_column(sa.String(20), default="pending")
    laptops_found: Mapped[int] = mapped_column(sa.Integer, default=0)


def init_db(db_path="laptops.db"):
    engine = sa.create_engine(f"sqlite:///{db_path}")
    Base.metadata.create_all(engine)
    return engine
