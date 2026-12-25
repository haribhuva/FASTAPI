#!/usr/bin/env bash
# Load a backup into a NEW database, and count what is inside (lesson 103).
# It never touches a database that exists already. On the server, in "backend":
#     bash deploy/restore.sh backups/library-....dump library_try
#     DROP=1 bash deploy/restore.sh backups/library-....dump library_try
# With DROP=1, the new database is removed at the end. This is the monthly test.
set -euo pipefail

if [ $# -ne 2 ]; then
  echo "Usage: bash deploy/restore.sh FILE NEW_DATABASE" >&2
  exit 2
fi
file=$1
new=$2
if ! [[ $new =~ ^[a-z_][a-z0-9_]*$ ]]; then
  echo "The new name may have only small letters, digits and _" >&2
  exit 2
fi

inside() {
  docker compose exec -T database "$@"
}

[ -s "$file" ] || { echo "There is no backup in $file" >&2; exit 1; }

# Stops here if the name is taken. So nothing can be overwritten.
inside createdb --username library "$new"
finish() {
  inside dropdb --username library --if-exists "$new"
}
good=""
at_the_end() {
  if [ -z "$good" ]; then
    echo "It failed. We remove the half-filled database." >&2
    finish
  fi
}
trap at_the_end EXIT

# All or nothing.
inside pg_restore --username library --dbname "$new" --no-owner \
  --single-transaction < "$file"

inside psql --username library --dbname "$new" --no-psqlrc --tuples-only --no-align \
  --field-separator ': ' --set ON_ERROR_STOP=1 --command "
    SELECT 'migration', version_num FROM alembic_version
    UNION ALL SELECT 'books', count(*)::text FROM books
    UNION ALL SELECT 'members', count(*)::text FROM members
    UNION ALL SELECT 'loans', count(*)::text FROM loans
    UNION ALL SELECT 'reviews', count(*)::text FROM reviews"
good=yes
if [ -n "${DROP:-}" ]; then
  finish
  echo "The backup is good. The test database is gone again."
else
  echo "The backup is in the database $new."
fi
