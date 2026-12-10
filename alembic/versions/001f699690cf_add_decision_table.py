
"""add decision table

Revision ID: 001f699690cf
Revises: f4d95d72a62d
Create Date: 2026-12-10 17:36:04.163406

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = '001f699690cf'
down_revision: Union[str, Sequence[str], None] = 'f4d95d72a62d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


# PostgreSQL ENUM types
decision_category = postgresql.ENUM(
    'PERSONAL',
    'CAREER',
    'EDUCATION',
    'FINANCIAL',
    'BUSINESS',
    'OTHER',
    name='decisioncategory'
)

decision_priority = postgresql.ENUM(
    'LOW',
    'MEDIUM',
    'HIGH',
    'CRITICAL',
    name='decisionpriority'
)

decision_status = postgresql.ENUM(
    'DRAFT',
    'ACTIVE',
    'COMPLETED',
    'CANCELLED',
    name='decisionstatus'
)


def upgrade() -> None:
    """Upgrade schema."""

    bind = op.get_bind()

    # Create PostgreSQL ENUM types first
    decision_category.create(bind, checkfirst=True)
    decision_priority.create(bind, checkfirst=True)
    decision_status.create(bind, checkfirst=True)

    # Add new decision columns
    op.add_column(
        'decisions',
        sa.Column('category', decision_category, nullable=False)
    )

    op.add_column(
        'decisions',
        sa.Column('priority', decision_priority, nullable=False)
    )

    op.add_column(
        'decisions',
        sa.Column('status', decision_status, nullable=False)
    )

    op.add_column(
        'decisions',
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False)
    )

    # Intentional email column alteration
    op.alter_column(
        'users',
        'email',
        existing_type=sa.VARCHAR(length=255),
        type_=sa.String(length=55),
        existing_nullable=False
    )


def downgrade() -> None:
    """Downgrade schema."""

    # Reverse the email alteration
    op.alter_column(
        'users',
        'email',
        existing_type=sa.String(length=55),
        type_=sa.VARCHAR(length=255),
        existing_nullable=False
    )

    # Drop columns before dropping their ENUM types
    op.drop_column('decisions', 'updated_at')
    op.drop_column('decisions', 'status')
    op.drop_column('decisions', 'priority')
    op.drop_column('decisions', 'category')

    # Drop PostgreSQL ENUM types
    bind = op.get_bind()

    decision_status.drop(bind, checkfirst=True)
    decision_priority.drop(bind, checkfirst=True)
    decision_category.drop(bind, checkfirst=True)
