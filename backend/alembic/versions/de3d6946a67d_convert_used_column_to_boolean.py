"""convert_used_column_to_boolean

Revision ID: de3d6946a67d
Revises: d1305b31fbbf
Create Date: 2025-10-27 23:25:09.699734

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'de3d6946a67d'
down_revision: Union[str, Sequence[str], None] = 'd1305b31fbbf'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Converter coluna "used" de Integer para Boolean
    # PostgreSQL não permite conversão direta, então precisamos criar uma nova coluna
    op.add_column('client_password_resets', sa.Column('used_new', sa.Boolean(), nullable=True))
    
    # Atualizar valores: 0 = False, 1 = True
    op.execute("UPDATE client_password_resets SET used_new = (used = 1)")
    
    # Remover coluna antiga
    op.drop_column('client_password_resets', 'used')
    
    # Renomear nova coluna
    op.alter_column('client_password_resets', 'used_new', new_column_name='used', nullable=False, server_default='false')


def downgrade() -> None:
    """Downgrade schema."""
    # Converter de volta Boolean para Integer
    op.add_column('client_password_resets', sa.Column('used_old', sa.Integer(), nullable=True))
    
    # Atualizar valores: False = 0, True = 1
    op.execute("UPDATE client_password_resets SET used_old = CASE WHEN used THEN 1 ELSE 0 END")
    
    # Remover coluna antiga
    op.drop_column('client_password_resets', 'used')
    
    # Renomear nova coluna
    op.alter_column('client_password_resets', 'used_old', new_column_name='used', nullable=False, server_default='0')
