"""Inicialización esquema agenda"""

from alembic import op
import sqlalchemy as sa

revision = "001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "franjas_cupo",
        sa.Column("id", sa.String(64), primary_key=True),
        sa.Column("sede_id", sa.String(64), nullable=False),
        sa.Column("especialidad", sa.String(120), nullable=False),
        sa.Column("profesional_nombre", sa.String(150), nullable=False),
        sa.Column("fecha_hora_inicio", sa.DateTime(timezone=True), nullable=False),
        sa.Column("fecha_hora_fin", sa.DateTime(timezone=True), nullable=False),
        sa.Column("disponible", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        schema="agenda",
    )
    op.create_index("ix_franjas_sede_disp", "franjas_cupo", ["sede_id", "especialidad", "disponible"], schema="agenda")


def downgrade() -> None:
    op.drop_index("ix_franjas_sede_disp", table_name="franjas_cupo", schema="agenda")
    op.drop_table("franjas_cupo", schema="agenda")
