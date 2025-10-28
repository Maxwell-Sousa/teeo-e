"""Add client_password_reset table

Revision ID: d1305b31fbbf
Revises: 21dd2fccc2f0
Create Date: 2025-10-27 22:52:48.441448

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'd1305b31fbbf'
down_revision: Union[str, Sequence[str], None] = '21dd2fccc2f0'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        'client_password_resets',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('code', sa.String(6), nullable=False),
        sa.Column('email', sa.String(255), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('used', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('client_id', sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(['client_id'], ['clients.id'], ),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_client_password_resets_id'), 'client_password_resets', ['id'], unique=False)
    op.create_index(op.f('ix_client_password_resets_email'), 'client_password_resets', ['email'], unique=False)
    op.create_index(op.f('ix_client_password_resets_code'), 'client_password_resets', ['code'], unique=True)


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(op.f('ix_client_password_resets_code'), table_name='client_password_resets')
    op.drop_index(op.f('ix_client_password_resets_email'), table_name='client_password_resets')
    op.drop_index(op.f('ix_client_password_resets_id'), table_name='client_password_resets')
    op.drop_table('client_password_resets')
