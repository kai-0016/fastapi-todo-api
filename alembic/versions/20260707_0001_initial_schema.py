"""initial schema

Revision ID: 20260707_0001
Revises:
Create Date: 2026-07-07 16:10:00.000000
"""

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa
import sqlmodel


revision: str = "20260707_0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("username", sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column("hashed_password", sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column("disabled", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_users_username", "users", ["username"], unique=True)

    op.create_table(
        "todo",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("title", sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column("completed", sa.Boolean(), nullable=False),
        sa.Column("owner_id", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["owner_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_todo_completed", "todo", ["completed"], unique=False)
    op.create_index("ix_todo_owner_id", "todo", ["owner_id"], unique=False)
    op.create_index("ix_todo_title", "todo", ["title"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_todo_title", table_name="todo")
    op.drop_index("ix_todo_owner_id", table_name="todo")
    op.drop_index("ix_todo_completed", table_name="todo")
    op.drop_table("todo")
    op.drop_index("ix_users_username", table_name="users")
    op.drop_table("users")
