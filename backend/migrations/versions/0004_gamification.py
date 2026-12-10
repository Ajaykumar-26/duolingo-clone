"""add gamification streak hearts daily activity achievements

Revision ID: 0004_gamification
Revises: 0003_user_exercise_progress
Create Date: 2026-12-11

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "0004_gamification"
down_revision: Union[str, Sequence[str], None] = "0003_user_exercise_progress"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.batch_alter_table("user_stats") as batch_op:
        batch_op.add_column(sa.Column("longest_streak", sa.Integer(), server_default="0", nullable=False))
        batch_op.add_column(sa.Column("last_activity_date", sa.Date(), nullable=True))
        batch_op.add_column(sa.Column("hearts_updated_at", sa.DateTime(timezone=True), nullable=True))
        batch_op.add_column(sa.Column("daily_goal", sa.Integer(), server_default="50", nullable=False))

    op.create_table(
        "daily_activity",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("activity_date", sa.Date(), nullable=False),
        sa.Column("xp_earned", sa.Integer(), server_default="0", nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "activity_date", name="uq_daily_activity_user_date"),
    )
    op.create_index("ix_daily_activity_id", "daily_activity", ["id"], unique=False)
    op.create_index("ix_daily_activity_user_id", "daily_activity", ["user_id"], unique=False)
    op.create_index("ix_daily_activity_activity_date", "daily_activity", ["activity_date"], unique=False)

    op.create_table(
        "achievements",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("code", sa.String(length=50), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code"),
    )
    op.create_index("ix_achievements_id", "achievements", ["id"], unique=False)

    op.create_table(
        "user_achievements",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("achievement_id", sa.Integer(), nullable=False),
        sa.Column("earned_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.ForeignKeyConstraint(["achievement_id"], ["achievements.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "achievement_id", name="uq_user_achievement"),
    )
    op.create_index("ix_user_achievements_id", "user_achievements", ["id"], unique=False)
    op.create_index("ix_user_achievement_user_id", "user_achievements", ["user_id"], unique=False)
    op.create_index("ix_user_achievement_achievement_id", "user_achievements", ["achievement_id"], unique=False)


def downgrade() -> None:
    op.drop_table("user_achievements")
    op.drop_table("achievements")
    op.drop_table("daily_activity")
    with op.batch_alter_table("user_stats") as batch_op:
        batch_op.drop_column("daily_goal")
        batch_op.drop_column("hearts_updated_at")
        batch_op.drop_column("last_activity_date")
        batch_op.drop_column("longest_streak")
