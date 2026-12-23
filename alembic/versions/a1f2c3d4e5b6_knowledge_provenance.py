"""knowledge provenance

Revision ID: a1f2c3d4e5b6
Revises: 16c30d63ec7f
Create Date: 2026-12-23 10:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a1f2c3d4e5b6'
down_revision: Union[str, Sequence[str], None] = '16c30d63ec7f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add provenance columns to knowledge_repo."""
    with op.batch_alter_table('knowledge_repo') as batch_op:
        batch_op.add_column(sa.Column('source_identifier', sa.String(length=500), nullable=True))
        batch_op.add_column(sa.Column('captured_at', sa.DateTime(), nullable=True))
        batch_op.add_column(sa.Column('verification_status', sa.String(length=20), nullable=False, server_default='unverified'))


def downgrade() -> None:
    """Remove provenance columns from knowledge_repo."""
    with op.batch_alter_table('knowledge_repo') as batch_op:
        batch_op.drop_column('verification_status')
        batch_op.drop_column('captured_at')
        batch_op.drop_column('source_identifier')
