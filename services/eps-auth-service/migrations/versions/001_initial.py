"""Inicialización esquema eps"""

from alembic import op
import sqlalchemy as sa

revision = "001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "afiliados",
        sa.Column("documento", sa.String(32), primary_key=True),
        sa.Column("nombre_completo", sa.String(150), nullable=False),
        sa.Column("eps_codigo", sa.String(64), nullable=False),
        sa.Column("activo", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        schema="eps",
    )
    op.create_table(
        "autorizaciones",
        sa.Column("codigo", sa.String(64), primary_key=True),
        sa.Column("afiliado_documento", sa.String(32), nullable=False),
        sa.Column("eps_codigo", sa.String(64), nullable=False),
        sa.Column("especialidad", sa.String(120), nullable=False),
        sa.Column("vigente_hasta", sa.Date(), nullable=False),
        sa.Column("estado", sa.String(32), nullable=False),
        schema="eps",
    )


def downgrade() -> None:
    op.drop_table("autorizaciones", schema="eps")
    op.drop_table("afiliados", schema="eps")
