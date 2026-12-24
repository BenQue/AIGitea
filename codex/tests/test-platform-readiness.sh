#!/usr/bin/env bash
set -euo pipefail

root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
test_root="$(mktemp -d)"
trap 'rm -rf "$test_root"' EXIT

bash "$root/codex/install-skills.sh" "$test_root/home" >/dev/null

# #480: the report includes the catalog review deadline, so every call names a
# date. Without it this suite would start failing by itself when the catalog
# becomes overdue and would block unrelated changes.
# The date is the catalog's own publication day, so a later revision needs no edit here.
today="$(jq -er .published_at "$root/architecture/catalog.json")"
readiness() {
  bash "$root/codex/tools/aisoft-platform-readiness.sh" --today "$today" "$@"
}

# #416: the live report runs on the Mac only. CI runs on Linux, so every live
# case below sees a uname that answers Darwin; FAKE_UNAME picks another host.
mkdir -p "$test_root/bin"
cat >"$test_root/bin/uname" <<'EOF'
#!/usr/bin/env bash
if [[ "${1:-}" == -s ]]; then
  printf '%s\n' "${FAKE_UNAME:-Darwin}"
else
  exec /usr/bin/uname "$@"
fi
EOF
chmod +x "$test_root/bin/uname"
export PATH="$test_root/bin:$PATH"

fake_broker="$test_root/fake-broker"
cat >"$fake_broker" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
operation=''
while (($#)); do
  case "$1" in
    --operation) operation="$2"; shift 2 ;;
    --project) shift 2 ;;
    *) exit 2 ;;
  esac
done
case "$operation" in
  gitea.repo.read) printf '%s\n' '{"default_branch":"main","has_actions":true}' ;;
  gitea.protection.read)
    if [[ "${FAKE_PROTECTION_GAP:-0}" == "1" ]]; then
      printf '%s\n' '{"enable_status_check":false,"status_check_contexts":[]}'
    else
      printf '%s\n' '{"enable_status_check":true,"status_check_contexts":["CI / verify (pull_request)"]}'
    fi
    ;;
  orbstack.vm.units.read)
    case "${FAKE_UNITS:-pass}" in
      pass)
        printf '%s\n' '{"status":"PASS","timer_count":2,"timers":[
          {"timer":"a.timer","enabled":true,"failures_24h":0},
          {"timer":"b.timer","enabled":false,"failures_24h":7}]}'
        ;;
      none) printf '%s\n' '{"status":"PASS","timer_count":0,"timers":[]}' ;;
      gap)
        printf '%s\n' '{"status":"PASS","timer_count":2,"timers":[
          {"timer":"a.timer","enabled":true,"failures_24h":49},
          {"timer":"b.timer","enabled":true,"failures_24h":0}]}'
        ;;
      missing)
        printf '%s\n' '{"code":"REQUEST_DENIED","message":"requested operation is not allowlisted","status":"BLOCKED_EXTERNAL"}' >&2
        exit 20
        ;;
      malformed) printf '%s\n' '{"status":"PASS","timers":[{"timer":"a.timer","enabled":true}]}' ;;
      broken)
        printf '%s\n' '{"code":"HOST_COMMAND_FAILED","message":"structured host operation failed","status":"BLOCKED_EXTERNAL"}' >&2
        exit 20
        ;;
    esac
    ;;
  *) exit 2 ;;
esac
EOF
chmod +x "$fake_broker"

# #397: PAT_AGE reads a fixture credential root only, never the real store,
# and never opens a token (the fixture token is unreadable on purpose).
creds="$test_root/credentials"
mkdir -p "$creds/manager/.rotation-manager-mutation"
: >"$creds/manager/audit.token"
chmod 000 "$creds/manager/audit.token"
printf 'issue=1\n' >"$creds/manager/audit.token-created-by-issue-1"
touch -t "$(date -v-10d +%Y%m%d%H%M 2>/dev/null || date -d '10 days ago' +%Y%m%d%H%M)" \
  "$creds/manager/audit.token-created-by-issue-1"
printf '{"observed_at":%s}\n' "$(($(date +%s) - 200 * 86400))" \
  >"$creds/manager/.rotation-manager-mutation/provenance.json"
printf '{"phase":"complete"}\n' >"$creds/manager/.rotation-manager-mutation/journal.json"
# A receipt whose transaction never completed is not a rotation (provenance is
# written before the journal reaches complete).
mkdir -p "$creds/projects/aisoft-platform/.rotation-project-agent"
printf '{"observed_at":%s}\n' "$(date +%s)" >"$creds/projects/aisoft-platform/.rotation-project-agent/provenance.json"
printf '{"phase":"revoked"}\n' >"$creds/projects/aisoft-platform/.rotation-project-agent/journal.json"

output="$(readiness \
  --repo "$root" --home "$test_root/home" --broker "$fake_broker" --credential-root "$creds")"
# Two manager credentials plus one agent per project, none of which has metadata.
note="$(grep -E '^PAT_AGE NOTE checked=[0-9]+ over_180d=1 unknown=[0-9]+$' <<<"$output")"
checked="$(sed -E 's/.*checked=([0-9]+).*/\1/' <<<"$note")"
unknown="$(sed -E 's/.*unknown=([0-9]+)$/\1/' <<<"$note")"
[[ "$checked" == "$((unknown + 2))" && "$unknown" -gt 0 ]]
grep -Eq '^  PAT_AGE manager/audit.token 1[01]d source=marker$' <<<"$output"
grep -Eq '^  PAT_AGE manager/mutation.token 200d source=receipt OVER$' <<<"$output"
grep -Fq '  PAT_AGE projects/aisoft-platform/project-agent.token unknown' <<<"$output"
grep -Fq 'SOURCE PASS' <<<"$output"
grep -Eq '^CATALOG_REVIEW (PASS|NOTE due-soon) revision=' <<<"$output"
grep -Fq 'INSTALLED_CODEX PASS' <<<"$output"
grep -Fq 'INSTALLED_CLAUDE NOT_INSTALLED' <<<"$output"
grep -Fq 'LIVE_REPO PASS' <<<"$output"
grep -Fq 'LIVE_PROTECTION PASS status_check=true contexts=1' <<<"$output"
# A disabled timer's past failures do not count against readiness.
grep -Fq 'LIVE_VM_TIMERS PASS enabled=1 failing=0' <<<"$output"

# #480: the catalog review deadline. It is a NOTE from 30 days before the day
# the catalog stops validating, and a GAP after it. An isolated checkout whose
# other layers all pass proves which line moved the exit code.
review_repo="$test_root/review-repo"
mkdir -p "$review_repo/codex/runtime" "$review_repo/codex/config" "$review_repo/skill-for-claude" \
  "$review_repo/architecture/bin"
cp -R "$root/codex/runtime/aisoft_architecture" "$review_repo/codex/runtime/"
cp "$root/architecture/bin/aisoft-architecture" "$review_repo/architecture/bin/"
cp -R "$root/architecture/schemas" "$review_repo/architecture/"
cp "$root/codex/config/gitea-labels.json" "$root"/codex/tests/fixtures/manifests/*.json "$review_repo/codex/config/"
printf '#!/usr/bin/env bash\necho CLEAN\n' >"$review_repo/codex/check-drift.sh"
cp "$review_repo/codex/check-drift.sh" "$review_repo/skill-for-claude/check-drift.sh"
git -C "$review_repo" init -q
git -C "$review_repo" -c user.name=t -c user.email=t@example.invalid commit -q --allow-empty -m fixture
review_case() {
  local expected_status="$1" date="$2" expected_line="$3" output status
  set +e
  output="$(today="$date" readiness --repo "$review_repo" --home "$test_root/home" --broker "$fake_broker" \
    --credential-root "$creds")"
  status=$?
  set -e
  if [[ "$status" != "$expected_status" ]] || ! grep -Fxq "$expected_line" <<<"$output"; then
    printf 'review case %s: status %s\n%s\n' "$date" "$status" "$output" >&2
    exit 1
  fi
}
# Dates and revision are fixed here so that the cases below can name them.
jq '.revision = "2026.12.0" | .published_at = "2026-12-24" | .review_by = "2027-03-24"
  | .components[].provenance |= (.retrieved_at = "2026-12-24" | .review_by = "2027-03-24")
  | (.components[] | select(has("package_release")).package_release)
    |= (.retrieved_at = "2026-12-24" | .packages[].released_at = "2026-12-01")' \
  "$root/architecture/catalog.json" >"$review_repo/architecture/catalog.json"
review_case 0 2027-02-21 'CATALOG_REVIEW PASS revision=2026.12.0 review_by=2027-03-24 days_left=31'
review_case 0 2027-02-22 'CATALOG_REVIEW NOTE due-soon revision=2026.12.0 review_by=2027-03-24 days_left=30'
review_case 0 2027-03-24 'CATALOG_REVIEW NOTE due-soon revision=2026.12.0 review_by=2027-03-24 days_left=0'
review_case 1 2027-03-25 'CATALOG_REVIEW GAP overdue revision=2026.12.0 review_by=2027-03-24 days_left=-1'
# A source due before the catalog decides the date.
jq '.components[5].provenance.review_by = "2027-02-01"' "$review_repo/architecture/catalog.json" >"$test_root/early.json"
cp "$review_repo/architecture/catalog.json" "$test_root/good-catalog.json"
cp "$test_root/early.json" "$review_repo/architecture/catalog.json"
review_case 0 2027-02-01 'CATALOG_REVIEW NOTE due-soon revision=2026.12.0 review_by=2027-02-01 days_left=0'
review_case 1 2027-02-02 'CATALOG_REVIEW GAP overdue revision=2026.12.0 review_by=2027-02-01 days_left=-1'
# A damaged, incomplete or undated catalog is a GAP, never a silent pass.
for filter in 'del(.review_by)' 'del(.components)' '.review_by = "soon"' 'del(.components[0].provenance.review_by)' \
  'del(.published_at)' 'del(.components[0].id)' '.components[0].provenance.retrieved_at = "2026-02-30"'; do
  jq "$filter" "$test_root/good-catalog.json" >"$review_repo/architecture/catalog.json"
  review_case 1 2026-12-24 'CATALOG_REVIEW GAP unreadable'
done
printf '{\n' >"$review_repo/architecture/catalog.json"
review_case 1 2026-12-24 'CATALOG_REVIEW GAP unreadable'
rm "$review_repo/architecture/catalog.json"
review_case 1 2026-12-24 'CATALOG_REVIEW GAP unreadable'
# A catalog whose schema is missing cannot be judged either.
cp "$test_root/good-catalog.json" "$review_repo/architecture/catalog.json"
review_case 0 2026-12-24 'CATALOG_REVIEW PASS revision=2026.12.0 review_by=2027-03-24 days_left=90'
mv "$review_repo/architecture/schemas" "$test_root/schemas-away"
review_case 1 2026-12-24 'CATALOG_REVIEW GAP unreadable'
mv "$test_root/schemas-away" "$review_repo/architecture/schemas"
# A malformed or empty --today is a usage error, not an unreadable catalog and
# not the default date.
for bad_today in 2026-13-40 20270222 2027-W08-1 ''; do
  set +e
  today="$bad_today" readiness --repo "$root" --home "$test_root/home" --broker "$fake_broker" \
    --credential-root "$creds" >"$test_root/bad-today.out" 2>/dev/null
  bad_today_status=$?
  set -e
  [[ "$bad_today_status" == 2 && ! -s "$test_root/bad-today.out" ]] || {
    echo "malformed --today '$bad_today': status $bad_today_status" >&2
    exit 1
  }
done

# On any host other than the Mac the live report refuses before reading a layer:
# the spy broker is never called and no state line is printed.
spy_broker="$test_root/spy-broker"
printf '#!/usr/bin/env bash\ntouch %q\nexit 2\n' "$test_root/spy-called" >"$spy_broker"
chmod +x "$spy_broker"
set +e
host_output="$(FAKE_UNAME=Linux readiness \
  --repo "$root" --home "$test_root/home" --broker "$spy_broker" --credential-root "$creds")"
host_status=$?
set -e
[[ "$host_status" == "2" ]]
grep -Fxq 'HOST ERROR host-mismatch os=Linux' <<<"$host_output"
grep -Fq 'check-installed-drift.sh --host vm' <<<"$host_output"
[[ "$(grep -c '' <<<"$host_output")" == 2 && ! -e "$test_root/spy-called" ]]
# The refusal comes before the repository and jq checks, so neither turns it into exit 1.
set +e
FAKE_UNAME=Linux readiness --repo /dev/null \
  --broker "$spy_broker" >"$test_root/host-norepo.out"
norepo_status=$?
mkdir -p "$test_root/nojq"
ln -s "$test_root/bin/uname" "$test_root/nojq/uname"
for tool in bash git dirname /usr/bin/env; do ln -sf "$(command -v "$tool")" "$test_root/nojq/"; done
FAKE_UNAME=Linux PATH="$test_root/nojq" "$test_root/nojq/bash" "$root/codex/tools/aisoft-platform-readiness.sh" \
  --today "$today" \
  --repo "$root" --broker "$spy_broker" >"$test_root/host-nojq.out"
nojq_status=$?
set -e
[[ "$norepo_status" == 2 && "$nojq_status" == 2 ]]
grep -Fxq 'HOST ERROR host-mismatch os=Linux' "$test_root/host-norepo.out"
grep -Fxq 'HOST ERROR host-mismatch os=Linux' "$test_root/host-nojq.out"
[[ ! -e "$test_root/spy-called" ]]

none_output="$(FAKE_UNITS=none readiness \
  --repo "$root" --home "$test_root/home" --broker "$fake_broker" --credential-root "$creds")"
grep -Fq 'LIVE_VM_TIMERS PASS enabled=0 failing=0' <<<"$none_output"

for mode in gap missing broken malformed; do
  set +e
  units_output="$(FAKE_UNITS="$mode" readiness \
    --repo "$root" --home "$test_root/home" --broker "$fake_broker" --credential-root "$creds")"
  units_status=$?
  set -e
  [[ "$units_status" == "1" ]]
  case "$mode" in
    gap) grep -Fq 'LIVE_VM_TIMERS GAP enabled=2 failing=a.timer:49' <<<"$units_output" ;;
    missing) grep -Fq 'LIVE_VM_TIMERS BLOCKED operation-not-installed' <<<"$units_output" ;;
    broken | malformed) grep -Fq 'LIVE_VM_TIMERS BLOCKED unreadable' <<<"$units_output" ;;
  esac
done

set +e
gap_output="$(FAKE_PROTECTION_GAP=1 readiness \
  --repo "$root" --home "$test_root/home" --broker "$fake_broker" --credential-root "$creds")"
gap_status=$?
set -e
[[ "$gap_status" == "1" ]]
grep -Fq 'LIVE_PROTECTION GAP status_check=false contexts=0' <<<"$gap_output"

# #403: --render-readme reads source files only. Every row, value and source is
# asserted on an isolated checkout built from the synthetic manifests (#380), so
# a missing fact can be injected without touching the real ones.
render_repo="$test_root/render-repo"
mkdir -p "$render_repo/codex/config" "$render_repo/usage" "$render_repo/.claude-plugin" \
  "$render_repo/codex/vendor/superpowers/v0" "$render_repo/architecture"
cp "$root"/codex/tests/fixtures/manifests/*.json "$render_repo/codex/config/"
for file in codex/config/installed-drift-baseline.json codex/config/gitea-labels.json \
  usage/bundle.json .claude-plugin/marketplace.json architecture/catalog.json; do
  cp "$root/$file" "$render_repo/$file"
done
cp "$root"/codex/vendor/superpowers/*/manifest.json "$render_repo/codex/vendor/superpowers/v0/"
git -C "$render_repo" init -q
git -C "$render_repo" -c user.name=t -c user.email=t@example.invalid commit -q --allow-empty -m fixture
config="$render_repo/codex/config"
# The source column names files by path; only the label is built from $label so the
# #380 guard keeps meaning "reads a real manifest".
label=codex/config
# shellcheck disable=SC2016 # backticks are literal Markdown, not expansions
expected="$(
  printf '%s\n' '| 项 | 值 | 来源 |' '|---|---|---|'
  printf '| 源码 | `%s` | `git rev-parse HEAD` |\n' "$(git -C "$render_repo" rev-parse --short=12 HEAD)"
  printf '| 治理仓库 | %s | `%s/gitea-governance.json` `.repositories` |\n' \
    "$(jq '.repositories | length' "$config/gitea-governance.json")" "$label"
  printf '| broker typed 操作 | %s | `%s/host-access-broker.json` `.operations` |\n' \
    "$(jq '.operations | length' "$config/host-access-broker.json")" "$label"
  printf '| installer 安装面 | %s | `codex/config/installed-drift-baseline.json` `.hosts` |\n' \
    "$(jq '[.hosts[] | keys[]] | unique | length' "$config/installed-drift-baseline.json")"
  printf '| 规范标签 | %s（type/* %s） | `codex/config/gitea-labels.json` `.canonical` |\n' \
    "$(jq '.canonical | length' "$config/gitea-labels.json")" \
    "$(jq '[.canonical[] | select(.name | startswith("type/"))] | length' "$config/gitea-labels.json")"
  printf '| 使用发布包最新版本 | %s | `usage/bundle.json` `.releases[-1]` |\n' \
    "$(jq -r '.releases[-1].version' "$render_repo/usage/bundle.json")"
  printf '| Matt pin | %s | `.claude-plugin/marketplace.json` |\n' \
    "$(jq -r '.plugins[] | select(.name == "mattpocock-skills") | .source | "\(.ref) `\(.sha[0:12])`"' \
      "$render_repo/.claude-plugin/marketplace.json")"
  printf '| superpowers pin | %s | `codex/vendor/superpowers/*/manifest.json` |\n' \
    "$(jq -r '"\(.tag) `\(.commit[0:12])`"' "$render_repo"/codex/vendor/superpowers/v0/manifest.json)"
  printf '| architecture catalog | %s | `architecture/catalog.json` `.revision` |\n' \
    "$(jq -r '.revision' "$render_repo/architecture/catalog.json")"
)"
# A broker that records any call proves it is never consulted.
spy_broker="$test_root/spy-broker"
printf '#!/usr/bin/env bash\necho called >>"%s"\nexit 2\n' "$test_root/spy-calls" >"$spy_broker"
chmod +x "$spy_broker"
# --render-readme reads source files only, so it runs on any host (#416).
[[ "$(FAKE_UNAME=Linux readiness --render-readme \
  --repo "$render_repo" --broker "$spy_broker")" == "$expected" ]]
[[ ! -e "$test_root/spy-calls" ]]

# A missing key, a wrong type or a missing pin fails the render with nothing on
# stdout -- never a row reading 0 or null.
render_must_fail() {
  local file="$1" filter="$2" saved="$test_root/render-saved.json" status output
  cp "$render_repo/$file" "$saved"
  jq "$filter" "$saved" >"$render_repo/$file"
  set +e
  output="$(readiness --render-readme \
    --repo "$render_repo" 2>/dev/null)"
  status=$?
  set -e
  cp "$saved" "$render_repo/$file"
  [[ "$status" == "1" && -z "$output" ]] || {
    echo "render accepted $file with $filter" >&2
    exit 1
  }
}
render_must_fail "$label/host-access-broker.json" 'del(.operations)'
render_must_fail "$label/gitea-governance.json" '.repositories = "x"'
render_must_fail codex/config/installed-drift-baseline.json '.hosts = {}'
render_must_fail usage/bundle.json '.releases[-1].version = null'
render_must_fail .claude-plugin/marketplace.json '(.plugins[] | select(.name == "mattpocock-skills") | .source) |= del(.sha)'
render_must_fail architecture/catalog.json 'del(.revision)'
render_must_fail architecture/catalog.json '.revision = ""'
render_must_fail .claude-plugin/marketplace.json '.plugins |= map(select(.name != "mattpocock-skills"))'
render_must_fail .claude-plugin/marketplace.json '.plugins += [.plugins[] | select(.name == "mattpocock-skills")]'
superpowers_manifest=codex/vendor/superpowers/v0/manifest.json
render_must_fail "$superpowers_manifest" 'del(.commit)'
render_must_fail "$superpowers_manifest" '.tag = ""'
# Two JSON documents in one file are two pins, not one.
render_must_fail "$superpowers_manifest" '., .'
# Two vendored superpowers versions are an ambiguous pin.
mkdir -p "$render_repo/codex/vendor/superpowers/v1"
cp "$render_repo/$superpowers_manifest" "$render_repo/codex/vendor/superpowers/v1/manifest.json"
render_must_fail "$superpowers_manifest" '.'

printf '%s\n' 'platform readiness tests passed'
