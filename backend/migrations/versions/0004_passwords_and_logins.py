"""passwords and logins

Comes after: 0003
"""

import sqlalchemy as sa
from alembic import op

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("members", sa.Column("password_hash", sa.String(255), nullable=True))
    op.add_column(
        "members",
        sa.Column(
            "is_librarian", sa.Boolean(), server_default=sa.false(), nullable=False
        ),
    )
    op.create_table(
        "login_sessions",
        sa.Column("fingerprint", sa.String(length=64), nullable=False),
        sa.Column("member_id", sa.Integer(), nullable=False),
        sa.Column("ends_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["member_id"],
            ["members.id"],
            name=op.f("fk_login_sessions_member_id"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("fingerprint", name=op.f("pk_login_sessions")),
    )
    op.create_index(
        op.f("ix_login_sessions_member_id"), "login_sessions", ["member_id"]
    )
    op.create_index(op.f("ix_login_sessions_ends_at"), "login_sessions", ["ends_at"])


def downgrade() -> None:
    op.drop_table("login_sessions")
    op.drop_column("members", "is_librarian")
    op.drop_column("members", "password_hash")
