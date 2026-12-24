#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
TEST_ROOT="$(mktemp -d)"
trap 'rm -rf -- "$TEST_ROOT"' EXIT
PREFIX="$TEST_ROOT/prefix"

bash "$ROOT/architecture/install.sh" --prefix "$PREFIX" >/dev/null
FIRST_MANIFEST="$TEST_ROOT/first"
find "$PREFIX" -type f -print0 | sort -z | xargs -0 shasum -a 256 >"$FIRST_MANIFEST"

bash "$ROOT/architecture/install.sh" --prefix "$PREFIX" >/dev/null
SECOND_MANIFEST="$TEST_ROOT/second"
find "$PREFIX" -type f -print0 | sort -z | xargs -0 shasum -a 256 >"$SECOND_MANIFEST"
cmp "$FIRST_MANIFEST" "$SECOND_MANIFEST"

"$PREFIX/bin/aisoft-architecture" validate \
  --catalog "$PREFIX/share/aisoft-architecture/catalog.json" \
  --profiles-dir "$PREFIX/share/aisoft-architecture/profiles" \
  --schema-dir "$PREFIX/share/aisoft-architecture/schemas" \
  --project "$PREFIX/share/aisoft-architecture/templates/project-architecture.example.json" \
  --repo-root "$PREFIX/share/aisoft-architecture" \
  --today 2026-12-24 >/dev/null

# A pinned older revision resolves from the installed release snapshots (#409).
pinned="$TEST_ROOT/pinned.json"
# Component versions come from that snapshot, as the project would have written.
python3 -I - "$ROOT/architecture" "$pinned" <<'PY'
import json, pathlib, sys
root, output = map(pathlib.Path, sys.argv[1:])
project = json.loads((root / "fixtures/valid/windows-project.json").read_text())
catalog = json.loads((root / "catalog-releases/2026.09.0/catalog.json").read_text())
versions = {item["id"]: item["version"] for item in catalog["components"]}
project["catalog_revision"] = catalog["revision"]
for declared in project["components"]:
    declared["version"] = versions[declared["component_id"]]
output.write_text(json.dumps(project))
PY
"$PREFIX/bin/aisoft-architecture" validate \
  --catalog "$PREFIX/share/aisoft-architecture/catalog.json" \
  --catalog-releases "$PREFIX/share/aisoft-architecture/catalog-releases" \
  --profiles-dir "$PREFIX/share/aisoft-architecture/profiles" \
  --schema-dir "$PREFIX/share/aisoft-architecture/schemas" \
  --project "$pinned" \
  --today 2026-12-24 | grep -Fq '"catalog_behind":{"current":"2026.12.0","pinned":"2026.09.0"}'

[[ ! -e "$PREFIX/.aisoft" ]]
[[ ! -e "$PREFIX/architecture.lock.json" ]]
echo "architecture installer idempotence: PASS"
