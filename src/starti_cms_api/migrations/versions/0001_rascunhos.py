"""Extensão vector e tabela de rascunhos

Revision ID: 0001
Revises:
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # Os embeddings do RAG (E09) usam pgvector; a extensão entra já na base do serviço.
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    op.create_table(
        "rascunhos",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("tipo", sa.String(40), nullable=False),
        sa.Column("titulo", sa.String(200), nullable=False),
        sa.Column("corpo", sa.Text(), nullable=False),
        sa.Column("status", sa.String(20), nullable=False, server_default="pendente"),
        sa.Column("criado_em", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_rascunhos_status_criado_em", "rascunhos", ["status", "criado_em"])


def downgrade() -> None:
    op.drop_index("ix_rascunhos_status_criado_em", table_name="rascunhos")
    op.drop_table("rascunhos")
