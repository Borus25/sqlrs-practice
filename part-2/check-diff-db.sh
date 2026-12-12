#!/usr/bin/env bash
set -euo pipefail
repo=${1:-.}
rev=1cee541ac253948fb680d5dbe3f28e1ef1a5f029
work=$(mktemp -d)
prefix=diffdb_verify_${BASHPID}_${RANDOM}
dbs=()
cleanup() {
  for db in "${dbs[@]}"; do dropdb --if-exists "$db"; done
  rm -rf "$work"
}
trap cleanup EXIT
for f in left/{main,schema,data}.sql right/{main,schema,data}.sql right/features/audit_trigger.sql; do
  mkdir -p "$work/original/$(dirname "$f")"
  git -C "$repo" show "$rev:testdata/diff-db/$f" > "$work/original/$f"
done
cp -R "$work/original" "$work/refactored"
cp -R "$(dirname "${BASH_SOURCE[0]}")/diff-db-refactored/." "$work/refactored/"
rm "$work/refactored/left/schema.sql" "$work/refactored/right/schema.sql"
for side in left right; do
  for variant in original refactored; do
    db=${prefix}_${variant}_${side}
    createdb --template=template0 "$db"
    dbs+=("$db")
    (cd "$work/$variant/$side"; psql -X -q -v ON_ERROR_STOP=1 -d "$db" -f main.sql)
    for mode in schema data; do
      pg_dump --no-owner --no-privileges "--${mode}-only" "$db" | sed -E '/^\\(un)?restrict[[:space:]]/d' > "$work/$variant.$side.$mode"
    done
  done
  for mode in schema data; do
    diff -u "$work/original.$side.$mode" "$work/refactored.$side.$mode"
    echo "OK: $side $mode"
  done
done
db=${prefix}_wrong_order
createdb --template=template0 "$db"
dbs+=("$db")
if psql -X -q -1 -v ON_ERROR_STOP=1 -v VERBOSITY=verbose -d "$db" -f "$work/refactored/right/wrong-order.sql" > "$work/negative" 2>&1; then
  echo 'ERROR: wrong-order case unexpectedly passed' >&2
  exit 1
fi
grep -E '42703:.*column "role"' "$work/negative" || { cat "$work/negative" >&2; exit 1; }
echo 'OK: wrong order rejected (42703)'
