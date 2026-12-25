#!/usr/bin/env bash
# Write the whole database into one file (lesson 103). Visitors may stay inside.
# Run it on the server, in the folder "backend":
#     bash deploy/backup.sh               into the folder "backups"
#     KEEP_DAYS=30 bash deploy/backup.sh  keep the old ones longer than 14 days
#     KEEP_ALL=1 bash deploy/backup.sh    delete nothing. Use this after an accident
# The file holds private data. Copy it to another computer, and keep it secret there.
set -euo pipefail  # stop at the first error
umask 077          # only you may read the files

folder=${FOLDER:-backups}
database=${DATABASE:-library}
days=${KEEP_DAYS:-14}
fewest=7  # so many stay in any case, however old they are

inside() {
  docker compose exec -T database "$@"
}

mkdir -p "$folder"
file="$folder/$database-$(date -u +%Y-%m-%dT%H-%M-%S).dump"
# It gets its real name only at the end. So half a backup never looks like a whole one.
trap 'rm -f "$file.part"' EXIT
inside pg_dump --username library --format=custom "$database" > "$file.part"
# Can the list of contents be read? This is only a first look. See restore.sh.
inside pg_restore --list < "$file.part" > /dev/null
mv "$file.part" "$file"
echo "written: $file ($(wc -c < "$file") bytes)"

if [ -n "${KEEP_ALL:-}" ]; then
  exit 0
fi
# Only now, when the new one is there, the old ones may go. And only our own files.
# The names begin with the date. So the newest ones stand first, and we skip them.
find "$folder" -maxdepth 1 -type f -name "$database-????-??-??T??-??-??.dump" \
  | sort --reverse | tail -n "+$((fewest + 1))" | while read -r old; do
  find "$old" -mtime "+$days" -print -delete
done
