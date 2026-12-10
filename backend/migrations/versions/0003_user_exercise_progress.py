"""add correctly answered exercise progress

Revision ID: 0003_user_exercise_progress
Revises: 0002_user_progress
Create Date: 2026-12-10

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "0003_user_exercise_progress"
down_revision: Union[str, Sequence[str], None] = "0002_user_progress"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "user_exercise_progress",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("exercise_id", sa.Integer(), nullable=False),
        sa.Column(
            "answered_correctly_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["exercise_id"], ["exercises.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "user_id",
            "exercise_id",
            name="uq_user_exercise_progress",
        ),
    )
    op.create_index(
        "ix_user_exercise_progress_id",
        "user_exercise_progress",
        ["id"],
        unique=False,
    )
    op.create_index(
        "ix_user_exercise_progress_user_id",
        "user_exercise_progress",
        ["user_id"],
        unique=False,
    )
    op.create_index(
        "ix_user_exercise_progress_exercise_id",
        "user_exercise_progress",
        ["exercise_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_table("user_exercise_progress")
