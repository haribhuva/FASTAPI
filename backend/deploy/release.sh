#!/usr/bin/env bash
# Put a new version in place while visitors are inside (lesson 80).
# Run it on the server, in the folder "backend":  bash deploy/release.sh
set -euo pipefail  # stop at the first error

copies=${COPIES:-2}

compose() {
  docker compose -f compose.yaml -f compose.internet.yaml --profile app "$@"
}

old=$(compose ps --quiet app)

echo "1. build the new version"
compose build app

echo "2. change the tables. The old version must be able to live with them (lesson 43)"
compose run --rm migrate

echo "3. start $copies new copies beside the old ones"
if ! compose up --detach --wait --no-deps --no-recreate \
  --scale "app=$(($(wc -w <<<"$old") + copies))" app; then
  echo "The new version is not well. We take it away, and the old one goes on."
  for copy in $(compose ps --all --quiet app); do
    grep --quiet "$copy" <<<"$old" || docker rm --force "$copy"
  done
  exit 1
fi

echo "4. the new worker. If a new kind of job came before it, it is tried again later"
compose up --detach --no-deps worker

echo "5. say goodbye to the old copies, one after another"
for copy in $old; do
  docker stop "$copy"
  docker rm "$copy"
done
