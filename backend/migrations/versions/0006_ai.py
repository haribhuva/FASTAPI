"""ai

Comes after: 0005
"""

import sqlalchemy as sa
from alembic import op
from pgvector.sqlalchemy import Vector

revision = "0006"
down_revision = "0005"
branch_labels = None
depends_on = None


def upgrade() -> None:
    if op.get_bind().dialect.name == "postgresql":
        op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    op.add_column(
        "books", sa.Column("about", sa.Text(), server_default="", nullable=False)
    )
    op.create_table(
        "passages",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("book_id", sa.Integer(), nullable=False),
        sa.Column("made_by", sa.String(length=100), nullable=False),
        sa.Column("place", sa.Integer(), nullable=False),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column(
            "meaning", Vector(384).with_variant(sa.JSON(), "sqlite"), nullable=False
        ),
        sa.ForeignKeyConstraint(
            ["book_id"],
            ["books.id"],
            name=op.f("fk_passages_book_id"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_passages")),
        # Its index begins with book_id, so the foreign key needs no other one.
        sa.UniqueConstraint(
            "book_id", "made_by", "place", name=op.f("uq_passages_book_id")
        ),
        sqlite_autoincrement=True,
    )
    op.create_table(
        "review_summaries",
        sa.Column("book_id", sa.Integer(), nullable=False),
        sa.Column("reviews", sa.Integer(), nullable=False),
        sa.Column("facts", sa.JSON(), nullable=False),
        sa.ForeignKeyConstraint(
            ["book_id"],
            ["books.id"],
            name=op.f("fk_review_summaries_book_id"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("book_id", name=op.f("pk_review_summaries")),
    )
    op.create_table(
        "ai_spending",
        sa.Column("day", sa.Date(), nullable=False),
        sa.Column("member_id", sa.Integer(), autoincrement=False, nullable=False),
        sa.Column("millionths", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("day", "member_id", name=op.f("pk_ai_spending")),
    )


def downgrade() -> None:
    op.drop_table("ai_spending")
    op.drop_table("review_summaries")
    op.drop_table("passages")
    # The extension stays. Perhaps somebody else in this database needs it, too.
    op.drop_column("books", "about")
