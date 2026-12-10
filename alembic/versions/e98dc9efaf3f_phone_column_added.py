"""phone column added

Revision ID: e98dc9efaf3f
Revises: 
Create Date: 2026-12-10 13:18:06.983807

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e98dc9efaf3f'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('users',sa.Column('phoneNumber',sa.String(20),nullable=True))


def downgrade() -> None:
    """Downgrade schema."""
    pass
