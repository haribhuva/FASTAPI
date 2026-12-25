"""an index for the search in titles

Without it, a word that is in no title makes PostgreSQL read all books (lesson 100).

Comes after: 0006
"""

from alembic import op

revision = "0007"
down_revision = "0006"
branch_labels = None
depends_on = None


def upgrade() -> None:
    if op.get_bind().dialect.name == "postgresql":
        op.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm")
    # Nobody can change a book meanwhile. With 100,000 books, this took 3 seconds.
    op.create_index(
        "ix_books_title_parts",
        "books",
        ["title"],
        postgresql_using="gin",
        postgresql_ops={"title": "gin_trgm_ops"},
    )


def downgrade() -> None:
    op.drop_index("ix_books_title_parts", table_name="books")
    if op.get_bind().dialect.name == "postgresql":
        op.execute("DROP EXTENSION IF EXISTS pg_trgm")
