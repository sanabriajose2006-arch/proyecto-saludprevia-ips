from datetime import datetime
from urllib.parse import parse_qs, urlencode, urlparse, urlunparse

from app.config import settings
from sqlalchemy import DateTime, String, Text, UniqueConstraint
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


def _normalize_async_url(raw_url: str) -> tuple[str, dict]:
    url = raw_url.strip()
    if url.startswith("postgres://"):
        url = "postgresql+asyncpg://" + url[len("postgres://"):]
    elif url.startswith("postgresql://"):
        url = "postgresql+asyncpg://" + url[len("postgresql://"):]

    parsed = urlparse(url)
    qs = parse_qs(parsed.query)
    use_ssl = "neon.tech" in (parsed.hostname or "") or qs.get("sslmode", [""])[0] in ("require", "verify-full")
    for k in ("sslmode", "channel_binding"):
        qs.pop(k, None)
    clean_query = urlencode({k: v[0] for k, v in qs.items()})
    clean_url = urlunparse(parsed._replace(query=clean_query))
    connect_args = {"timeout": 15}
    if use_ssl:
        connect_args["ssl"] = "require"
    return clean_url, connect_args


_db_url, _connect_args = _normalize_async_url(settings.database_url)
engine = create_async_engine(
    _db_url,
    echo=False,
    pool_pre_ping=True,
    pool_recycle=300,
    pool_size=5,
    max_overflow=5,
    connect_args=_connect_args,
)
SessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


class CitaORM(Base):
    __tablename__ = "citas"
    __table_args__ = (
        UniqueConstraint("franja_id", name="uq_citas_franja_id"),
        {"schema": settings.db_schema},
    )

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    franja_id: Mapped[str] = mapped_column(String(64), nullable=False)
    afiliado_documento: Mapped[str] = mapped_column(String(32), nullable=False)
    eps_codigo: Mapped[str] = mapped_column(String(64), nullable=False)
    autorizacion_codigo: Mapped[str | None] = mapped_column(String(64), nullable=True)
    usuario_sub: Mapped[str] = mapped_column(String(120), nullable=False, default="sistema")
    estado: Mapped[str] = mapped_column(String(32), nullable=False)
    creada_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class AuditoriaEventoORM(Base):
    __tablename__ = "auditoria_eventos"
    __table_args__ = {"schema": settings.db_schema}

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    entidad: Mapped[str] = mapped_column(String(64), nullable=False)
    entidad_id: Mapped[str] = mapped_column(String(64), nullable=False)
    accion: Mapped[str] = mapped_column(String(64), nullable=False)
    actor: Mapped[str] = mapped_column(String(120), nullable=False)
    trace_id: Mapped[str] = mapped_column(String(64), nullable=False)
    detalle_json: Mapped[str] = mapped_column(Text, nullable=False)
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class EventoProcesadoORM(Base):
    __tablename__ = "eventos_procesados"
    __table_args__ = {"schema": settings.db_schema}

    event_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    consumidor: Mapped[str] = mapped_column(String(64), nullable=False)
    procesado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


async def get_db():
    async with SessionLocal() as session:
        yield session
