from datetime import date, timedelta

from app.domain.models import AfiliadoDomain, AutorizacionDomain, validar_cobertura
from app.infra.db import AfiliadoORM, AutorizacionORM
from opentelemetry import trace
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

tracer = trace.get_tracer("eps-auth-service")


async def validar_afiliado_y_autorizacion(
    db: AsyncSession, documento: str, eps_codigo: str, especialidad: str, autorizacion_codigo: str | None = None
) -> dict:
    with tracer.start_as_current_span("eps.validar_autorizacion") as span:
        span.set_attribute("eps.codigo", eps_codigo)
        span.set_attribute("eps.especialidad", especialidad)
        af_row = (
            await db.execute(
                select(AfiliadoORM).where(
                    AfiliadoORM.documento == documento, AfiliadoORM.eps_codigo == eps_codigo
                )
            )
        ).scalar_one_or_none()
        afiliado = AfiliadoDomain(af_row.documento, af_row.eps_codigo, af_row.activo) if af_row else None

        aut_dom = None
        if autorizacion_codigo:
            aut_row = await db.get(AutorizacionORM, autorizacion_codigo)
            if aut_row:
                aut_dom = AutorizacionDomain(
                    aut_row.codigo,
                    aut_row.afiliado_documento,
                    aut_row.eps_codigo,
                    aut_row.especialidad,
                    aut_row.vigente_hasta,
                    aut_row.estado,
                )

        ok, motivo = validar_cobertura(afiliado, aut_dom, especialidad, date.today())
        return {"autorizado": ok, "motivo": motivo}


async def consultar_autorizacion_publica(db: AsyncSession, codigo: str) -> AutorizacionORM | None:
    return await db.get(AutorizacionORM, codigo)


async def seed_initial_eps(db: AsyncSession) -> int:
    existing = (await db.execute(select(AfiliadoORM.documento).limit(1))).first()
    if existing:
        return 0
    db.add_all([
        AfiliadoORM(documento="10203040", nombre_completo="Carlos Gómez", eps_codigo="EPS-SANITAS", activo=True),
        AfiliadoORM(documento="50607080", nombre_completo="Ana Pérez", eps_codigo="EPS-SURA", activo=True),
        AutorizacionORM(
            codigo="AUT-2026-001",
            afiliado_documento="50607080",
            eps_codigo="EPS-SURA",
            especialidad="Pediatría",
            vigente_hasta=date.today() + timedelta(days=60),
            estado="VIGENTE",
        ),
    ])
    await db.commit()
    return 3
