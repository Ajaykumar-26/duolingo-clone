"""add learner progress tables

Revision ID: 0002_user_progress
Revises: 0001_initial_schema
Create Date: 2026-12-10

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "0002_user_progress"
down_revision: Union[str, Sequence[str], None] = "0001_initial_schema"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "user_course_progress",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("course_id", sa.Integer(), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.ForeignKeyConstraint(["course_id"], ["courses.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "course_id", name="uq_user_course_progress"),
    )
    op.create_index("ix_user_course_progress_id", "user_course_progress", ["id"], unique=False)
    op.create_index("ix_user_course_progress_user_id", "user_course_progress", ["user_id"], unique=False)
    op.create_index("ix_user_course_progress_course_id", "user_course_progress", ["course_id"], unique=False)

    op.create_table(
        "user_skill_progress",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("skill_id", sa.Integer(), nullable=False),
        sa.Column("unlocked_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.ForeignKeyConstraint(["skill_id"], ["skills.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "skill_id", name="uq_user_skill_progress"),
    )
    op.create_index("ix_user_skill_progress_id", "user_skill_progress", ["id"], unique=False)
    op.create_index("ix_user_skill_progress_user_id", "user_skill_progress", ["user_id"], unique=False)
    op.create_index("ix_user_skill_progress_skill_id", "user_skill_progress", ["skill_id"], unique=False)

    op.create_table(
        "user_lesson_progress",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("lesson_id", sa.Integer(), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.ForeignKeyConstraint(["lesson_id"], ["lessons.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "lesson_id", name="uq_user_lesson_progress"),
    )
    op.create_index("ix_user_lesson_progress_id", "user_lesson_progress", ["id"], unique=False)
    op.create_index("ix_user_lesson_progress_user_id", "user_lesson_progress", ["user_id"], unique=False)
    op.create_index("ix_user_lesson_progress_lesson_id", "user_lesson_progress", ["lesson_id"], unique=False)


def downgrade() -> None:
    op.drop_table("user_lesson_progress")
    op.drop_table("user_skill_progress")
    op.drop_table("user_course_progress")
