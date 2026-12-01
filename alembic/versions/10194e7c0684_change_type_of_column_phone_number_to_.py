"""Change type of column 'phone_number' to string

Revision ID: 10194e7c0684
Revises: 4e4000df1da1
Create Date: 2026-10-08 19:17:52.315071

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '10194e7c0684'
down_revision: Union[str, Sequence[str], None] = '4e4000df1da1'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""


    with op.batch_alter_table("users") as batch_op:
        batch_op.alter_column(
            "phone_number",
            existing_type=sa.Integer(),
            type_=sa.String(),
            existing_nullable=False
        
        )





def downgrade() -> None:
    """Downgrade schema."""

def downgrade() -> None:
    with op.batch_alter_table("users") as batch_op:
        batch_op.alter_column(
            "phone_number",
            existing_type=sa.String(),
            type_=sa.Integer(),
            existing_nullable=False
        )