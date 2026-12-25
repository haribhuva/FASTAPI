#!/usr/bin/env bash
# Put a new version in place while visitors are inside (lesson 80).
# Run it on the server, in the folder "backend":
#     bash deploy/release.sh              as many copies as before, or 2
#     COPIES=3 bash deploy/release.sh     another number of copies
#     BACK=1 bash deploy/release.sh       go back to older code. The tables stay
set -euo pipefail  # stop at the first error

compose() {
  docker compose -f compose.yaml -f compose.internet.yaml --profile app "$@"
}

# With --all, because a release that broke off may have left stopped copies.
old=$(compose ps --all --quiet app)
running=$(wc -w <<<"$old")
copies=${COPIES:-$((running > 0 ? running : 2))}
if [ -n "$old" ]; then
  old_image=$(docker inspect --format '{{.Image}}' "${old%%$'\n'*}")
fi

echo "1. build the new version"
compose build app

if [ -z "${BACK:-}" ]; then
  echo "2. change the tables. The old version must be able to live with them (lesson 43)"
  compose run --rm migrate
else
  echo "2. the tables stay as they are. Old code does not know the newest migration"
fi

echo "3. start $copies new copies beside the old ones, and wait at most two minutes"
if ! compose up --detach --wait --wait-timeout 120 --no-deps --no-recreate \
  --scale "app=$((running + copies))" app; then
  echo "The new version is not well. We take it away, and the old one goes on."
  for copy in $(compose ps --all --quiet app); do
    grep --quiet "$copy" <<<"$old" || docker rm --force "$copy"
  done
  # The name must not lead to the bad version when somebody starts a box later.
  if [ -n "$old" ]; then
    docker tag "$old_image" smart-library
  fi
  exit 1
fi

echo "4. the new worker. If a new kind of job came before it, it is tried again later"
compose up --detach --no-deps worker

echo "5. say goodbye to the old copies, one after another"
for copy in $old; do
  docker stop "$copy"
  docker rm "$copy"
done
