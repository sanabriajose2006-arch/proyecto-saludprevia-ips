from datetime import datetime
from sqlalchemy import Boolean, DateTime, Index, String
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from app.config import settings

engine = create_async_engine(settings.database_url, echo=False, pool_pre_ping=True)
SessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


class FranjaCupoORM(Base):
    __tablename__ = "franjas_cupo"
    __table_args__ = (
        Index("ix_franjas_sede_disp", "sede_id", "especialidad", "disponible"),
        {"schema": settings.db_schema},
    )

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    sede_id: Mapped[str] = mapped_column(String(64), nullable=False)
    especialidad: Mapped[str] = mapped_column(String(120), nullable=False)
    profesional_nombre: Mapped[str] = mapped_column(String(150), nullable=False)
    fecha_hora_inicio: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    fecha_hora_fin: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    disponible: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


async def get_db():
    async with SessionLocal() as session:
        yield session
