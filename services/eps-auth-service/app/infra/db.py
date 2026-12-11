from datetime import date

from app.config import settings
from sqlalchemy import Boolean, Date, String
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

engine = create_async_engine(settings.database_url, echo=False, pool_pre_ping=True)
SessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


class AfiliadoORM(Base):
    __tablename__ = "afiliados"
    __table_args__ = {"schema": settings.db_schema}

    documento: Mapped[str] = mapped_column(String(32), primary_key=True)
    nombre_completo: Mapped[str] = mapped_column(String(150), nullable=False)
    eps_codigo: Mapped[str] = mapped_column(String(64), nullable=False)
    activo: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class AutorizacionORM(Base):
    __tablename__ = "autorizaciones"
    __table_args__ = {"schema": settings.db_schema}

    codigo: Mapped[str] = mapped_column(String(64), primary_key=True)
    afiliado_documento: Mapped[str] = mapped_column(String(32), nullable=False)
    eps_codigo: Mapped[str] = mapped_column(String(64), nullable=False)
    especialidad: Mapped[str] = mapped_column(String(120), nullable=False)
    vigente_hasta: Mapped[date] = mapped_column(Date, nullable=False)
    estado: Mapped[str] = mapped_column(String(32), nullable=False)


async def get_db():
    async with SessionLocal() as session:
        yield session
