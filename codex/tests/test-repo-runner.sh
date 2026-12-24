#!/usr/bin/env bash
# #489: control flow of repo-runner.sh against a throwaway root and fake host
# commands. Nothing here talks to a real systemd, Gitea or act_runner.
#
# The fakes keep the properties the tool's safety rests on:
#   - a started service gets a new main PID, invocation id, cgroup and journal;
#   - `act_runner register` reads what its flags do not give from stdin, and an
#     existing .runner makes it ask about overwriting first (v1.0.7 register.go);
#   - every fake logs its own argv, so a credential on a command line is caught.
set -euo pipefail

ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
# Overridable so that a deliberately broken copy can prove a case turns red.
TOOL="${REPO_RUNNER_TOOL:-$ROOT/codex/tools/repo-runner.sh}"
TMP="$(mktemp -d)"
trap 'rm -rf -- "$TMP"' EXIT

SHIM="$TMP/bin"
export FAKE="$TMP/fake"
export REPO_RUNNER_SYSROOT="$TMP/sys"
RUNNER_USER="$(id -un)"
export RUNNER_USER
SYS="$REPO_RUNNER_SYSROOT"
UNITS="$SYS/etc/systemd/system"
INSTANCES="$SYS/opt/act-runner/instances"
SHARED=act_runner.service
REG_TOKEN=FAKEregistrationTOKEN0123456789abcdefABC
RUN_CREDENTIAL=fake-runtime-credential-value
export REG_TOKEN RUN_CREDENTIAL
mkdir -p "$SHIM"

cat >"$SHIM/id" <<'SH'
#!/usr/bin/env bash
if [[ "${1:-}" == -u && $# == 1 ]]; then printf '%s\n' "${FAKE_UID:-0}"; exit 0; fi
exec /usr/bin/id "$@"
SH

cat >"$SHIM/runuser" <<'SH'
#!/usr/bin/env bash
printf 'runuser %s\n' "$*" >>"$FAKE/calls"
[[ "$1" == -u && "$3" == -- ]] || exit 64
shift 3
exec "$@"
SH

cat >"$SHIM/timeout" <<'SH'
#!/usr/bin/env bash
shift
exec "$@"
SH

cat >"$SHIM/sleep" <<'SH'
#!/usr/bin/env bash
printf 'sleep %s\n' "$*" >>"$FAKE/calls"
if [[ -f "$FAKE/on-sleep" ]]; then
  mv "$FAKE/on-sleep" "$FAKE/on-sleep.ran"
  bash "$FAKE/on-sleep.ran"
fi
SH

cat >"$SHIM/ps" <<'SH'
#!/usr/bin/env bash
[[ ! -e "$FAKE/ps-denied" ]] || exit 1
cat "$FAKE/ps"
SH

cat >"$SHIM/journalctl" <<'SH'
#!/usr/bin/env bash
if [[ -e "$FAKE/journal-denied" ]]; then
  echo 'No journal files were opened due to insufficient permissions.' >&2
  exit 1
fi
inv=''
for arg in "$@"; do case "$arg" in _SYSTEMD_INVOCATION_ID=*) inv="${arg#*=}" ;; esac; done
if [[ -n "$inv" && -s "$FAKE/journal/$inv" ]]; then cat "$FAKE/journal/$inv"; else echo '-- No entries --'; fi
SH

cat >"$SHIM/gitea" <<'SH'
#!/usr/bin/env bash
printf 'gitea %s\n' "$*" >>"$FAKE/calls"
[[ ! -e "$FAKE/gitea-fail" ]] || { echo 'connection refused' >&2; exit 1; }
if [[ -e "$FAKE/gitea-garbage" ]]; then echo "warning: $REG_TOKEN"; fi
printf '%s\n' "$REG_TOKEN"
SH

cat >"$SHIM/act_runner" <<'SH'
#!/usr/bin/env bash
printf 'act_runner %s\n' "$*" >>"$FAKE/calls"
[[ "$1" == register ]] || exit 64
shift
config='' name='' address=''
while (($#)); do
  case "$1" in
    -c) config="$2"; shift 2 ;;
    --name) name="$2"; shift 2 ;;
    --instance) address="$2"; shift 2 ;;
    *) exit 64 ;;
  esac
done
file="$(sed -n 's/^  file: //p' "$REPO_RUNNER_SYSROOT$config")"
label="$(sed -n 's/^    - "\(.*\)"$/\1/p' "$REPO_RUNNER_SYSROOT$config")"
if [[ -f "$REPO_RUNNER_SYSROOT$file" ]]; then
  read -r _ || exit 1   # "overwrite local config? [y/N]" swallows the token
  exit 0
fi
echo 'Enter the runner token:'
read -r token || { echo EOF >&2; exit 1; }
[[ "$token" == "$REG_TOKEN" ]] || { echo 'bad token' >&2; exit 1; }
if [[ -e "$FAKE/register-fail" ]]; then
  echo "server rejected token $token" >&2
  exit 1
fi
jq -n --arg n "$name" --arg a "$address" --arg l "$label" --arg t "$RUN_CREDENTIAL" \
  '{id:7,uuid:"u",name:$n,token:$t,address:$a,labels:[$l],ephemeral:false}' \
  >"$REPO_RUNNER_SYSROOT$file"
echo 'Runner registered successfully.'
SH

cat >"$SHIM/systemd-analyze" <<'SH'
#!/usr/bin/env bash
printf 'systemd-analyze %s\n' "$*" >>"$FAKE/calls"
[[ ! -e "$FAKE/analyze-fail" ]]
SH

# Shared by the systemctl and systemd-run fakes.
cat >"$TMP/fake-lib.sh" <<'SH'
field() { cat "$FAKE/units/$1/$2" 2>/dev/null || true; }
put() { mkdir -p "$FAKE/units/$1"; printf '%s\n' "$3" >"$FAKE/units/$1/$2"; }
bring_up() { # unit slice name
  local unit="$1" slice="$2" name="$3" n pid inv cg
  n=$(( $(cat "$FAKE/seq") + 1 )); printf '%s\n' "$n" >"$FAKE/seq"
  pid=$((1000 + n)); inv="$(printf '%032d' "$n")"; cg="/$slice/$unit"
  put "$unit" active active; put "$unit" sub running
  put "$unit" pid "$pid"; put "$unit" inv "$inv"; put "$unit" cg "$cg"
  local dir="$REPO_RUNNER_SYSROOT/sys/fs/cgroup$cg"
  mkdir -p "$dir"
  printf '%s\n' "$pid" >"$dir/cgroup.procs"; : >"$dir/../cgroup.procs"
  printf '%s 1 5\n' "$pid" >>"$FAKE/ps"
  printf 'low 0\noom 0\noom_kill 0\n' >"$dir/memory.events"
  echo 1048576 >"$dir/memory.current"; echo 2097152 >"$dir/memory.peak"
  if [[ "$slice" == actrunners.slice ]]; then
    echo "${FAKE_CPU_MAX:-800000 100000}" >"$dir/cpu.max"; echo 6442450944 >"$dir/memory.max"
    echo '900000 100000' >"$dir/../cpu.max"; echo 11811160064 >"$dir/../memory.max"
    echo "${FAKE_SLICE_WEIGHT:-50}" >"$dir/../cpu.weight"
  else
    echo max >"$dir/memory.max"   # no CPU setting, no cpu.max file (as on the real host)
  fi
  if [[ ! -e "$FAKE/no-declare" ]]; then
    printf '2026-01-01T00:00:00+08:00 host act_runner[%s]: msg="runner: %s, with version: v1.0.7, with labels: [%s], declare successfully"\n' \
      "$pid" "$name" "${FAKE_DECLARED_LABEL:-ubuntu-latest}" >"$FAKE/journal/$inv"
  fi
}
bring_down() {
  local pid; pid="$(field "$1" pid)"
  put "$1" active inactive; put "$1" sub dead; put "$1" pid 0; put "$1" inv ''; put "$1" cg ''
  grep -v "^$pid " "$FAKE/ps" >"$FAKE/ps.new" || true; mv "$FAKE/ps.new" "$FAKE/ps"
}
SH

cat >"$SHIM/systemctl" <<'SH'
#!/usr/bin/env bash
set -euo pipefail
# shellcheck disable=SC1091
source "$FAKE/lib.sh"
verb="$1"; shift
if [[ "$verb" == show ]]; then
  unit="$1"
  [[ ! -e "$FAKE/show-denied" ]] || exit 1
  active="$(field "$unit" active)"
  printf 'LoadState=loaded\nActiveState=%s\nSubState=%s\nMainPID=%s\nInvocationID=%s\nControlGroup=%s\nNRestarts=0\nUnitFileState=%s\n' \
    "${active:-inactive}" "$(field "$unit" sub)" "$(field "$unit" pid)" "$(field "$unit" inv)" \
    "$(field "$unit" cg)" "$(field "$unit" enabled)"
  exit 0
fi
printf 'systemctl %s %s\n' "$verb" "$*" >>"$FAKE/calls"
unit="${1:-}"
case "$verb" in
  daemon-reload|reset-failed) ;;
  start)
    [[ ! -e "$FAKE/start-fail.$unit" ]] || exit 1
    case "$unit" in
      act_runner@*) id="${unit#act_runner@}"; id="${id%.service}"
        name="$(jq -r .name "$REPO_RUNNER_SYSROOT/opt/act-runner/instances/$id/.runner")"
        bring_up "$unit" actrunners.slice "$name" ;;
      *) bring_up "$unit" system.slice shared-runner ;;
    esac
    if [[ -e "$FAKE/kill-after.$unit" ]]; then rm "$FAKE/kill-after.$unit"; kill -TERM "$PPID"; fi ;;
  stop)
    [[ ! -e "$FAKE/stop-fail.$unit" ]] || exit 1
    if [[ -f "$FAKE/claim-on-stop.$unit" ]]; then cat "$FAKE/claim-on-stop.$unit" >>"$FAKE/journal/$(field "$unit" inv)"; fi
    bring_down "$unit" ;;
  enable) put "$unit" enabled enabled ;;
  disable) put "$unit" enabled disabled ;;
  *) exit 64 ;;
esac
SH

cat >"$SHIM/systemd-run" <<'SH'
#!/usr/bin/env bash
set -euo pipefail
printf 'systemd-run %s\n' "$*" >>"$FAKE/calls"
# shellcheck disable=SC1091
source "$FAKE/lib.sh"
for arg in "$@"; do case "$arg" in --unit=*) bring_up "${arg#--unit=}" actrunners.slice preflight ;; esac; done
SH

# macOS has no flock(1). This stand-in takes the same kernel lock on the
# inherited descriptor, so mutual exclusion is real on both systems.
if ! command -v flock >/dev/null; then
  cat >"$SHIM/flock" <<'SH'
#!/usr/bin/env bash
[[ "$1" == -n ]] || exit 64
exec python3 -c 'import fcntl, sys
try: fcntl.flock(int(sys.argv[1]), fcntl.LOCK_EX | fcntl.LOCK_NB)
except OSError: sys.exit(1)' "$2"
SH
fi
chmod +x "$SHIM"/*
export PATH="$SHIM:$PATH"

# --- helpers ----------------------------------------------------------------
fail() { printf 'FAIL: %s\n' "$1" >&2; [[ ! -f "$TMP/out" ]] || sed 's/^/  | /' "$TMP/out" >&2; exit 1; }
# run EXPECTED_STATUS ARGS...
run() {
  local want="$1" got=0
  shift
  # The outer redirection hides the shell's own notice when a case kills the tool.
  { bash "$TOOL" "$@" >"$TMP/out" 2>&1; } 2>/dev/null || got=$?
  [[ "$got" == "$want" ]] || fail "$* exited $got, expected $want"
}
has() { grep -Fq -- "$1" "$TMP/out" || fail "missing output: $1"; }
lacks() { if grep -Fq -- "$1" "$TMP/out"; then fail "unexpected output: $1"; fi; }
called() { grep -Fq -- "$1" "$FAKE/calls" || fail "expected call: $1"; }
not_called() { if grep -Fq -- "$1" "$FAKE/calls"; then fail "unexpected call: $1"; fi; }
# shellcheck disable=SC1091
state() { (source "$FAKE/lib.sh"; field "$1" "$2"); }
# shellcheck disable=SC1091
take_down() { (source "$FAKE/lib.sh"; bring_down "$1"); }
expect_state() { [[ "$(state "$1" "$2")" == "$3" ]] || fail "$1 $2 is '$(state "$1" "$2")', expected '$3'"; }
instance_id() { sed -n 's/^\[plan\] instance=//p' "$TMP/out"; }
claim_line() { printf '2026-01-01T0%s:00:00+08:00 host act_runner[1]: msg="task %s repo is demo/alpha https://github.com http://localhost:3000"\n' "$2" "$1"; }
claim() { claim_line "$2" "${3:-1}" >>"$FAKE/journal/$(state "$1" inv)"; }
# add_process UNIT PID PPID ELAPSED: a process inside the unit's cgroup
add_process() {
  printf '%s\n' "$2" >>"$SYS/sys/fs/cgroup$(state "$1" cg)/cgroup.procs"
  printf '%s %s %s\n' "$2" "$3" "$4" >>"$FAKE/ps"
}

# A host as it is before the switch: only the shared runner, enabled and running.
new_host() {
  rm -rf -- "$SYS" "$FAKE"
  mkdir -p "$UNITS" "$SYS/opt/act-runner" "$SYS/run" "$FAKE/units" "$FAKE/journal"
  cp "$TMP/fake-lib.sh" "$FAKE/lib.sh"
  echo 0 >"$FAKE/seq"; : >"$FAKE/ps"; : >"$FAKE/calls"
  # shellcheck disable=SC1091
  (source "$FAKE/lib.sh"; bring_up "$SHARED" system.slice shared-runner; put "$SHARED" enabled enabled)
  claim "$SHARED" 41
  : >"$FAKE/calls"
}
printf '# demo\ndemo/alpha\n\ndemo/beta  # second\n' >"$TMP/repos"
new_host
run 0 prepare --repo demo/alpha; A="$(instance_id)"
run 0 prepare --repo demo/beta; B="$(instance_id)"
UNIT_A="act_runner@$A.service"; UNIT_B="act_runner@$B.service"
# Building a host takes many tool runs, so each kind is built once and copied.
# Paths stay the same, only the contents of $SYS and $FAKE are swapped.
snapshot() { rm -rf -- "$TMP/host.$1"; mkdir "$TMP/host.$1"; cp -Rp "$SYS" "$TMP/host.$1/sys"; cp -Rp "$FAKE" "$TMP/host.$1/fake"; }
restore() {
  [[ -d "$TMP/host.$1" ]] || return 1
  rm -rf -- "$SYS" "$FAKE"
  cp -Rp "$TMP/host.$1/sys" "$SYS"; cp -Rp "$TMP/host.$1/fake" "$FAKE"
}
ready_host() {
  local repo
  ! restore ready || return 0
  new_host
  for repo in demo/alpha demo/beta; do
    run 0 prepare --repo "$repo" --apply
    run 0 register --repo "$repo" --apply
  done
  : >"$FAKE/calls"
  snapshot ready
}
switched_host() {
  ! restore switched || return 0
  ready_host; run 0 cutover --repos-file "$TMP/repos" --drained --apply; : >"$FAKE/calls"
  snapshot switched
}

# --- arguments --------------------------------------------------------------
for bad in alpha demo/ /alpha demo/../x demo/a/b 'demo/a b' -demo/alpha demo/.. 'demo/a;id' demo__x/y $'demo/a\nb'; do
  run 2 prepare --repo "$bad"
done
run 2 bogus
run 2
run 2 prepare
run 2 status --apply
run 2 cutover --drained
printf 'demo/alpha\ndemo/alpha\n' >"$TMP/dup"; run 2 cutover --repos-file "$TMP/dup" --drained; has duplicate
printf '# none\n' >"$TMP/empty"; run 2 cutover --repos-file "$TMP/empty" --drained
run 2 cutover --repos-file "$TMP/missing" --drained

# --- plan only by default ---------------------------------------------------
new_host
before="$(find "$SYS" "$FAKE/units" -exec ls -ld {} + | sort)"
FAKE_UID=1000 run 0 prepare --repo demo/alpha; has '[plan]'
run 0 register --repo demo/alpha; has '[plan]'
run 0 preflight --repos-file "$TMP/repos"; has '[plan]'
run 0 cutover --repos-file "$TMP/repos" --drained; has '[plan]'
run 0 retire-shared --repos-file "$TMP/repos" --accepting; has '[plan]'
run 0 rollback --repos-file "$TMP/repos" --drained; has '[plan]'
[[ "$before" == "$(find "$SYS" "$FAKE/units" -exec ls -ld {} + | sort)" ]] || fail 'plan mode changed the host'
[[ ! -s "$FAKE/calls" ]] || fail 'plan mode called a host command'
FAKE_UID=1000 run 1 prepare --repo demo/alpha --apply; has root

# --- prepare ----------------------------------------------------------------
run 0 prepare --repo demo/alpha --apply
[[ -d "$INSTANCES/$A/w" && -d "$INSTANCES/$A/cache" ]] || fail 'instance directories missing'
diff - "$INSTANCES/$A/config.yaml" <<YAML || fail 'config differs'
# managed by repo-runner.sh (#489)
runner:
  file: /opt/act-runner/instances/$A/.runner
  capacity: 1
  timeout: 45m
  labels:
    - "ubuntu-latest:host"
cache:
  dir: /opt/act-runner/instances/$A/cache
host:
  workdir_parent: /opt/act-runner/instances/$A/w
YAML
unit="$UNITS/act_runner@.service"
for line in 'Slice=actrunners.slice' 'CPUQuota=800%' 'MemoryMax=6G' 'Environment=HOME=/opt/act-runner' \
  "User=$RUNNER_USER" 'ExecStart=/usr/local/bin/act_runner daemon -c /opt/act-runner/instances/%i/config.yaml'; do
  grep -Fxq "$line" "$unit" || fail "unit lacks $line"
done
for line in 'CPUQuota=900%' 'MemoryMax=11G' 'CPUWeight=50'; do
  grep -Fxq "$line" "$UNITS/actrunners.slice" || fail "slice lacks $line"
done
grep -Fxq 'Repository=demo/alpha' "$UNITS/$UNIT_A.d/10-repository.conf" || fail 'instance is not bound to its repository'
called 'systemctl daemon-reload'
not_called 'systemctl start'; not_called 'systemctl enable'; not_called 'act_runner register'
# A job's Unix socket lives under <workdir_parent>/<16 hex>/tmp. sockaddr_un
# holds 107 bytes; 36 here is what keeps the longest known consumer inside it.
workdir="$(sed -n 's/^  workdir_parent: //p' "$INSTANCES/$A/config.yaml")"
((${#workdir} <= 36)) || fail "workdir_parent is ${#workdir} bytes, limit 36"
# again: nothing rewritten
before="$(find "$SYS/etc" "$SYS/opt" -type f -exec ls -li {} + | sort)"
run 0 prepare --repo demo/alpha --apply
[[ "$before" == "$(find "$SYS/etc" "$SYS/opt" -type f -exec ls -li {} + | sort)" ]] || fail 'second prepare rewrote files'
# the same instance must not be rebound to another repository
sed -i.bak 's#^Repository=.*#Repository=demo/other#' "$UNITS/$UNIT_A.d/10-repository.conf"
run 1 prepare --repo demo/alpha --apply; has instance-conflict

# --- register ---------------------------------------------------------------
new_host
run 1 register --repo demo/alpha --apply; has not-prepared
run 0 prepare --repo demo/alpha --apply
token_nowhere() {
  if grep -rFq "$REG_TOKEN" "$SYS" "$FAKE" "$TMP/out"; then fail "registration token leaked ($1)"; fi
}
touch "$FAKE/gitea-fail"; run 1 register --repo demo/alpha --apply; has token-unavailable
not_called 'act_runner register'; rm "$FAKE/gitea-fail"
touch "$FAKE/gitea-garbage"; run 1 register --repo demo/alpha --apply; token_nowhere 'unexpected gitea output'
not_called 'act_runner register'; rm "$FAKE/gitea-garbage"
touch "$FAKE/register-fail"; run 1 register --repo demo/alpha --apply; has registration-failed
has 'server rejected token <redacted>'; token_nowhere 'failed registration'
[[ ! -e "$INSTANCES/$A/.runner" ]] || fail 'failed registration left a .runner'
rm "$FAKE/register-fail"
run 0 register --repo demo/alpha --apply
called 'actions generate-runner-token --scope demo/alpha'
called "runuser -u $RUNNER_USER -- "
token_nowhere success
lacks "$RUN_CREDENTIAL"
# bash -x is the easiest way to print a secret by accident
rm "$INSTANCES/$A/.runner"
bash -x "$TOOL" register --repo demo/alpha --apply >"$TMP/out" 2>&1 || fail 'register under -x'
token_nowhere 'bash -x'
[[ -n "$(find "$INSTANCES/$A/.runner" -perm 600)" ]] || fail '.runner is not mode 600'
# registered already: verified, not repeated
: >"$FAKE/calls"
run 0 register --repo demo/alpha --apply; has 'already registered'
not_called generate-runner-token; not_called 'act_runner register'
edit_runner() { jq "$2" "$INSTANCES/$1/.runner" >"$TMP/runner.new"; cp "$TMP/runner.new" "$INSTANCES/$1/.runner"; }
edit_runner "$A" '.labels=["ubuntu-latest:docker://x"]'
run 1 register --repo demo/alpha --apply; has label-mismatch
edit_runner "$A" '.labels=["ubuntu-latest:host"] | .name="someone-else"'
run 1 register --repo demo/alpha --apply; has name-mismatch
edit_runner "$A" ".name=\"alpha-$A\" | .address=\"http://elsewhere\""
run 1 register --repo demo/alpha --apply; has address-mismatch
printf '{"token":"%s"' "$RUN_CREDENTIAL" >"$INSTANCES/$A/.runner"
run 1 register --repo demo/alpha --apply; has registration-unreadable
lacks "$RUN_CREDENTIAL"

# --- preflight --------------------------------------------------------------
ready_host
run 0 preflight --repos-file "$TMP/repos" --apply; has 'preflight: ok'
called 'systemd-analyze verify'; called 'systemd-run'; called '--slice=actrunners.slice'
called 'systemctl stop aisoft-repo-runner-preflight.service'
not_called 'systemctl start act_runner'
FAKE_CPU_MAX='max 100000' run 1 preflight --repos-file "$TMP/repos" --apply; has limit-not-effective
FAKE_SLICE_WEIGHT=100 run 1 preflight --repos-file "$TMP/repos" --apply; has limit-not-effective
touch "$FAKE/analyze-fail"; run 1 preflight --repos-file "$TMP/repos" --apply; has unit-invalid; rm "$FAKE/analyze-fail"
rm "$INSTANCES/$B/.runner"
run 1 preflight --repos-file "$TMP/repos" --apply; has not-registered

# --- status: five states, no verdict ----------------------------------------
status_of() { awk -v u="unit=$1" '$1==u{on=1} on&&/state=/{print; exit}' "$TMP/out"; }
switched_host
FAKE_UID=1000 run 0 status
[[ "$(status_of "$SHARED")" == *state=no-direct-child* ]] || fail 'status: no direct child'
has 'repository=demo/alpha'; has 'last_task=41'
has 'child_count=0 other_processes=0 oldest_child_elapsed_seconds=-'
has 'memory_max=max cpu_max=absent'; has 'memory_max=6442450944 cpu_max=800000/100000'
take_down "$UNIT_B"
add_process "$UNIT_A" 5001 "$(state "$UNIT_A" pid)" 77
add_process "$UNIT_A" 5002 5001 70
add_process "$SHARED" 5003 1 900
run 0 status
[[ "$(status_of "$UNIT_A")" == *state=step-running* ]] || fail 'status: step running'
[[ "$(status_of "$UNIT_B")" == *state=service-not-running* ]] || fail 'status: service not running'
[[ "$(status_of "$SHARED")" == *state=residual-process* ]] || fail 'status: residual process'
has 'child_count=1 other_processes=1 oldest_child_elapsed_seconds=77'
has 'oom=0 oom_kill=0'
rm "$SYS/sys/fs/cgroup$(state "$UNIT_A" cg)/cgroup.procs"
run 0 status
[[ "$(status_of "$UNIT_A")" == *state=evidence-unreadable* ]] || fail 'status: unreadable cgroup'
touch "$FAKE/ps-denied"; run 0 status
[[ "$(status_of "$SHARED")" == *state=evidence-unreadable* ]] || fail 'status: unreadable process table'
rm "$FAKE/ps-denied"; touch "$FAKE/journal-denied"; run 0 status; has 'last_task=unreadable'; rm "$FAKE/journal-denied"
for word in 空闲 已排空 idle Idle drained; do lacks "$word"; done

# --- cutover: refusals leave everything alone -------------------------------
untouched() {
  not_called 'systemctl start act_runner'; not_called 'systemctl stop act_runner'
  not_called 'systemctl disable'; not_called 'systemctl enable'
  expect_state "$SHARED" active active; expect_state "$SHARED" enabled enabled
}
cutover() { run "$1" cutover --repos-file "$TMP/repos" --drained --apply; }
ready_host
run 2 cutover --repos-file "$TMP/repos" --apply; has --drained; untouched
edit_runner "$B" '.labels=["other:host"]'; cutover 1; has label-mismatch; untouched
rm "$INSTANCES/$B/.runner"; cutover 1; has not-registered; untouched
ready_host; add_process "$SHARED" 6001 "$(state "$SHARED" pid)" 3; cutover 1; has step-running; untouched
ready_host; add_process "$SHARED" 6002 1 3; cutover 1; has residual-process; untouched
ready_host; touch "$FAKE/journal-denied"; cutover 1; has evidence-unreadable; untouched
# second reading: something that only shows up during the 30 seconds
ready_host; claim_line 42 2 >"$TMP/late"
printf 'cat "%s" >>"%s"\n' "$TMP/late" "$FAKE/journal/$(state "$SHARED" inv)" >"$FAKE/on-sleep"
cutover 1; has late-claim; called 'sleep 30'; untouched
ready_host; printf 'echo "6003 1 2" >>"%s"; echo 6003 >>"%s"\n' "$FAKE/ps" \
  "$SYS/sys/fs/cgroup$(state "$SHARED" cg)/cgroup.procs" >"$FAKE/on-sleep"
cutover 1; has residual-process; untouched
ready_host
printf 'source "%s"; bring_down %s; bring_up %s system.slice shared-runner\n' "$FAKE/lib.sh" "$SHARED" "$SHARED" >"$FAKE/on-sleep"
cutover 1; has service-restarted; not_called 'systemctl start act_runner@'
# a running instance missing from the list would keep claiming unnoticed
switched_host; printf 'demo/alpha\n' >"$TMP/short"
run 1 cutover --repos-file "$TMP/short" --drained --apply; has unlisted-instance

# --- cutover: success, repeat, partial failure, interruption ----------------
switched() {
  local u
  for u in "$UNIT_A" "$UNIT_B"; do expect_state "$u" active active; expect_state "$u" enabled enabled; done
}
ready_host; cutover 0; switched
[[ "$(grep -c '^sleep 30$' "$FAKE/calls")" == 1 ]] || fail 'expected exactly one 30 second wait'
not_called "systemctl stop $SHARED"; not_called "systemctl disable $SHARED"
expect_state "$SHARED" active active
: >"$FAKE/calls"; cutover 0; not_called 'systemctl start'; switched

ready_host; touch "$FAKE/start-fail.$UNIT_A"; cutover 1; has start-failed
has 'not attempted: demo/beta'; has 'shared runner was not touched'
expect_state "$UNIT_B" active ''; expect_state "$SHARED" active active; expect_state "$SHARED" enabled enabled
not_called "systemctl start $UNIT_B"; not_called "systemctl start $SHARED"
not_called "systemctl stop"
ready_host; touch "$FAKE/start-fail.$UNIT_B"; cutover 1; has 'running: demo/alpha'
expect_state "$UNIT_A" active active; not_called 'systemctl stop'
rm "$FAKE/start-fail.$UNIT_B"; cutover 0; switched
# started, but never declared itself to Gitea, with a wrong label or no limits
ready_host; touch "$FAKE/no-declare"; cutover 1; has not-declared; not_called "systemctl start $UNIT_B"
ready_host; FAKE_DECLARED_LABEL=other cutover 1; has not-declared
ready_host; FAKE_CPU_MAX='max 100000' cutover 1; has limit-not-effective; expect_state "$SHARED" active active

ready_host; touch "$FAKE/kill-after.$UNIT_A"; cutover 143
expect_state "$UNIT_A" active active; expect_state "$UNIT_A" enabled ''; expect_state "$UNIT_B" active ''
expect_state "$SHARED" active active
cutover 0; switched

# --- one writer at a time ---------------------------------------------------
ready_host; mkfifo "$TMP/hold"
printf 'touch "%s"; read -r _ <"%s"\n' "$TMP/waiting" "$TMP/hold" >"$FAKE/on-sleep"
bash "$TOOL" cutover --repos-file "$TMP/repos" --drained --apply >"$TMP/first" 2>&1 & first=$!
for _ in $(seq 1 100); do [[ -e "$TMP/waiting" ]] && break; /bin/sleep 0.1; done
[[ -e "$TMP/waiting" ]] || fail 'first run never reached its wait'
for command in 'prepare --repo demo/alpha' 'register --repo demo/alpha' "rollback --repos-file $TMP/repos --drained"; do
  # shellcheck disable=SC2086
  run 1 $command --apply; has locked
done
echo go >"$TMP/hold"; wait "$first" || fail 'first run failed'; switched

# --- retire-shared ----------------------------------------------------------
retire() { run "$1" retire-shared --repos-file "$TMP/repos" --accepting --apply; }
retired_host() { restore retired && return 0; switched_host; retire 0; : >"$FAKE/calls"; snapshot retired; }
switched_host
run 2 retire-shared --repos-file "$TMP/repos" --apply; has --accepting
expect_state "$SHARED" active active; not_called 'systemctl stop'
claim "$UNIT_A" 50; retire 0; has 'last_task=50'; called 'sleep 30'
expect_state "$SHARED" active inactive; expect_state "$SHARED" enabled disabled; switched
: >"$FAKE/calls"; retire 0; not_called 'systemctl stop'
ready_host; retire 1; has instance-not-running; expect_state "$SHARED" active active
switched_host; add_process "$SHARED" 7001 1 3; retire 1; has residual-process; expect_state "$SHARED" active active
switched_host; touch "$FAKE/stop-fail.$SHARED"; retire 1; has stop-failed; expect_state "$SHARED" enabled enabled
switched_host; claim_line 60 3 >"$FAKE/claim-on-stop.$SHARED"; retire 1; has late-claim
# a repository added later: the shared runner is already gone, nothing to drain
switched_host; retire 0
printf 'demo/alpha\ndemo/beta\ndemo/gamma\n' >"$TMP/three"
run 0 prepare --repo demo/gamma --apply; run 0 register --repo demo/gamma --apply
run 0 cutover --repos-file "$TMP/three" --drained --apply; has 'already retired'
expect_state "$SHARED" active inactive; expect_state "$SHARED" enabled disabled
# a daemon that exits non-zero on SIGTERM leaves "failed"; disabled, it is just as retired
retired_host
# shellcheck disable=SC1091
(source "$FAKE/lib.sh"; put "$SHARED" active failed)
cutover 0; has 'already retired'
# stopped by hand but still enabled is neither "running" nor "retired"
ready_host; take_down "$SHARED"; cutover 1; has shared-unexpected
not_called 'systemctl start'

# --- rollback ---------------------------------------------------------------
rollback() { run "$1" rollback --repos-file "$TMP/repos" --drained --apply; }
rolled_back() {
  local u
  for u in "$UNIT_A" "$UNIT_B"; do expect_state "$u" active inactive; expect_state "$u" enabled disabled; done
  expect_state "$SHARED" active active; expect_state "$SHARED" enabled enabled
}
retired_host; run 2 rollback --repos-file "$TMP/repos" --apply; has --drained; switched
rollback 0; rolled_back; called 'sleep 30'; has 'Gitea'
cutover 0; switched          # and forward again
retired_host; add_process "$UNIT_B" 8001 "$(state "$UNIT_B" pid)" 3; rollback 1; has step-running; switched
retired_host; add_process "$UNIT_B" 8002 1 3; rollback 1; has residual-process; switched
retired_host; claim "$UNIT_A" 70; claim_line 71 2 >"$TMP/late"
printf 'cat "%s" >>"%s"\n' "$TMP/late" "$FAKE/journal/$(state "$UNIT_A" inv)" >"$FAKE/on-sleep"
rollback 1; has late-claim; switched; expect_state "$SHARED" active inactive
retired_host; run 1 rollback --repos-file "$TMP/short" --drained --apply; has unlisted-instance; switched
# rollback itself failing: stay put, say so, finish on the next run
retired_host; touch "$FAKE/stop-fail.$UNIT_B"; rollback 1; has stop-failed
expect_state "$UNIT_B" active active; expect_state "$SHARED" active inactive
rm "$FAKE/stop-fail.$UNIT_B"; rollback 0; rolled_back
retired_host; touch "$FAKE/start-fail.$SHARED"; rollback 1; has start-failed; expect_state "$SHARED" active inactive
rm "$FAKE/start-fail.$SHARED"; rollback 0; rolled_back
retired_host; touch "$FAKE/kill-after.$SHARED"; rollback 143; rollback 0; rolled_back

# no secret reached any command line, output or file in the last full round
token_nowhere 'whole run'
printf 'PASS: repo-runner\n'
