"""Add first_access field to administrators

Revision ID: 21dd2fccc2f0
Revises: be440138c85e
Create Date: 2025-10-27 15:37:32.743375

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '21dd2fccc2f0'
down_revision: Union[str, Sequence[str], None] = 'be440138c85e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('administrators', sa.Column('first_access', sa.Boolean(), nullable=True, server_default='true'))


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('administrators', 'first_access')
