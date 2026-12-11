from dataclasses import dataclass
from datetime import datetime, timezone
import uuid


@dataclass
class CitaDomain:
    id: str
    franja_id: str
    afiliado_documento: str
    eps_codigo: str
    autorizacion_codigo: str | None
    usuario_sub: str
    estado: str
    creada_en: datetime

    @classmethod
    def crear(
        cls,
        franja_id: str,
        afiliado_documento: str,
        eps_codigo: str,
        autorizacion_codigo: str | None = None,
        usuario_sub: str = "sistema",
    ) -> "CitaDomain":
        if not franja_id or not afiliado_documento or not eps_codigo:
            raise ValueError("franja_id, afiliado_documento y eps_codigo son obligatorios")
        return cls(
            id=f"CIT-{uuid.uuid4().hex[:10].upper()}",
            franja_id=franja_id,
            afiliado_documento=afiliado_documento,
            eps_codigo=eps_codigo,
            autorizacion_codigo=autorizacion_codigo,
            usuario_sub=usuario_sub,
            estado="RESERVADA",
            creada_en=datetime.now(timezone.utc),
        )

    def confirmar_recordatorio(self) -> None:
        if self.estado != "RESERVADA":
            raise ValueError(f"No se puede confirmar una cita en estado {self.estado}")
        self.estado = "CONFIRMADA"

    def cancelar(self) -> None:
        if self.estado == "CANCELADA":
            raise ValueError("La cita ya se encuentra cancelada")
        self.estado = "CANCELADA"
