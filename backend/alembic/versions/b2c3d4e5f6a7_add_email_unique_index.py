"""add_email_unique_index

Revision ID: b2c3d4e5f6a7
Revises: a1b2c3d4e5f6
Create Date: 2026-02-28 00:00:00.000000

Add unique index on users.email to enforce email uniqueness at the database
level, preventing race-condition duplicates that the application-level check
cannot guard against.
"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = 'b2c3d4e5f6a7'
down_revision: Union[str, Sequence[str], None] = 'a1b2c3d4e5f6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add unique constraint and index on users.email."""
    op.create_index(
        op.f('ix_users_email'),
        'users',
        ['email'],
        unique=True,
    )


def downgrade() -> None:
    """Remove unique constraint and index on users.email."""
    op.drop_index(op.f('ix_users_email'), table_name='users')
