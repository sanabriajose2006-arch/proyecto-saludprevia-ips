"""Inicialización esquema citas"""

import sqlalchemy as sa
from alembic import op

revision = "001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "citas",
        sa.Column("id", sa.String(64), primary_key=True),
        sa.Column("franja_id", sa.String(64), nullable=False),
        sa.Column("afiliado_documento", sa.String(32), nullable=False),
        sa.Column("eps_codigo", sa.String(64), nullable=False),
        sa.Column("autorizacion_codigo", sa.String(64), nullable=True),
        sa.Column("usuario_sub", sa.String(120), nullable=False, server_default="sistema"),
        sa.Column("estado", sa.String(32), nullable=False),
        sa.Column("creada_en", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("franja_id", name="uq_citas_franja_id"),
        schema="citas",
    )
    op.create_table(
        "auditoria_eventos",
        sa.Column("id", sa.String(64), primary_key=True),
        sa.Column("entidad", sa.String(64), nullable=False),
        sa.Column("entidad_id", sa.String(64), nullable=False),
        sa.Column("accion", sa.String(64), nullable=False),
        sa.Column("actor", sa.String(120), nullable=False),
        sa.Column("trace_id", sa.String(64), nullable=False),
        sa.Column("detalle_json", sa.Text(), nullable=False),
        sa.Column("creado_en", sa.DateTime(timezone=True), nullable=False),
        schema="citas",
    )
    op.create_table(
        "eventos_procesados",
        sa.Column("event_id", sa.String(64), primary_key=True),
        sa.Column("consumidor", sa.String(64), nullable=False),
        sa.Column("procesado_en", sa.DateTime(timezone=True), nullable=False),
        schema="citas",
    )


def downgrade() -> None:
    op.drop_table("eventos_procesados", schema="citas")
    op.drop_table("auditoria_eventos", schema="citas")
    op.drop_table("citas", schema="citas")
