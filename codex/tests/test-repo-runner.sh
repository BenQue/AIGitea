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
GLOBAL=act_runner.service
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
      "$pid" "${FAKE_DECLARED_NAME:-$name}" "${FAKE_DECLARED_LABEL:-ubuntu-latest}" >"$FAKE/journal/$inv"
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
  if [[ -e "$FAKE/show-fails-once" ]]; then rm "$FAKE/show-fails-once"; exit 1; fi
  active="$(field "$unit" active)"
  printf 'LoadState=loaded\nActiveState=%s\nSubState=%s\nMainPID=%s\nInvocationID=%s\nControlGroup=%s\nNRestarts=0\nUnitFileState=%s\n' \
    "${active:-inactive}" "$(field "$unit" sub)" "$(field "$unit" pid)" "$(field "$unit" inv)" \
    "$(field "$unit" cg)" "$(cat "$FAKE/units/$unit/enabled" 2>/dev/null || echo disabled)"
  exit 0
fi
printf 'systemctl %s %s\n' "$verb" "$*" >>"$FAKE/calls"
unit="${1:-}"
case "$verb" in
  daemon-reload|reset-failed) ;;
  start)
    [[ ! -e "$FAKE/start-fail.$unit" ]] || exit 1
    # Nothing new comes up when the service is there already or on its way.
    case "$(field "$unit" active)" in active|activating) put "$unit" active active; exit 0 ;; esac
    case "$unit" in
      act_runner@*) id="${unit#act_runner@}"; id="${id%.service}"
        name="$(jq -r .name "$REPO_RUNNER_SYSROOT/opt/act-runner/instances/$id/.runner")"
        bring_up "$unit" actrunners.slice "$name" ;;
      *) bring_up "$unit" system.slice global-runner ;;
    esac
    [[ ! -e "$FAKE/show-denied-after-start" ]] || touch "$FAKE/show-denied"
    if [[ -e "$FAKE/kill-after.$unit" ]]; then rm "$FAKE/kill-after.$unit"; kill -TERM "$PPID"; fi ;;
  stop) bring_down "$unit" ;;
  enable) [[ ! -e "$FAKE/enable-fail" ]] || exit 1; put "$unit" enabled enabled ;;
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

# A host with nothing but the global runner, enabled and running.
new_host() {
  rm -rf -- "$SYS" "$FAKE"
  mkdir -p "$UNITS" "$SYS/opt/act-runner" "$SYS/run" "$FAKE/units" "$FAKE/journal"
  cp "$TMP/fake-lib.sh" "$FAKE/lib.sh"
  echo 0 >"$FAKE/seq"; : >"$FAKE/ps"; : >"$FAKE/calls"
  # shellcheck disable=SC1091
  (source "$FAKE/lib.sh"; bring_up "$GLOBAL" system.slice global-runner; put "$GLOBAL" enabled enabled)
  claim "$GLOBAL" 41
  : >"$FAKE/calls"
}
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
running_host() {
  ! restore running || return 0
  ready_host; start 0 demo/alpha; start 0 demo/beta; : >"$FAKE/calls"
  snapshot running
}
start() { run "$1" start --repo "$2" --apply; }

# --- arguments --------------------------------------------------------------
for bad in alpha demo/ /alpha demo/../x demo/a/b 'demo/a b' -demo/alpha demo/.. 'demo/a;id' demo__x/y $'demo/a\nb'; do
  run 2 prepare --repo "$bad"
done
run 2 bogus
run 2
run 2 prepare
run 2 status --apply
run 2 start
run 2 start --repo
run 2 start --repo demo/alpha --drained
# one-off commands of the switch, gone since the shared runner became the global one
for gone in cutover retire-shared rollback; do run 2 "$gone" --repo demo/alpha --apply; has 'unknown command'; done

# --- plan only by default ---------------------------------------------------
new_host
before="$(find "$SYS" "$FAKE/units" -exec ls -ld {} + | sort)"
FAKE_UID=1000 run 0 prepare --repo demo/alpha; has '[plan]'
run 0 register --repo demo/alpha; has '[plan]'
run 0 preflight --repo demo/alpha; has '[plan]'
run 0 start --repo demo/alpha; has '[plan]'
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
# Right name, address and label, but nothing the daemon could log in with.
for missing in 'del(.id)' '.id=0' 'del(.uuid)' '.uuid=""' 'del(.token)' '.token=""' '.token=null'; do
  ready_host; edit_runner "$A" "$missing"
  for command in register preflight start; do
    run 1 "$command" --repo demo/alpha --apply; has registration-incomplete; lacks "$RUN_CREDENTIAL"
  done
  not_called 'systemctl start act_runner'; not_called generate-runner-token
done
# Readable by others: preflight and start refuse, register repairs it.
ready_host; chmod 644 "$INSTANCES/$A/.runner"
for command in preflight start; do run 1 "$command" --repo demo/alpha --apply; has registration-exposed; done
run 0 register --repo demo/alpha --apply; run 0 preflight --repo demo/alpha --apply
# A link planted by a job is not a registration, and what it points to is not
# ours to change. A dangling one must not become the place to register into.
mv "$INSTANCES/$A/.runner" "$INSTANCES/$A/elsewhere"; chmod 640 "$INSTANCES/$A/elsewhere"
ln -s elsewhere "$INSTANCES/$A/.runner"; : >"$FAKE/calls"
for command in register preflight start; do run 1 "$command" --repo demo/alpha --apply; has registration-exposed; done
[[ -n "$(find "$INSTANCES/$A/elsewhere" -perm 640)" ]] || fail 'refused a link but changed its target'
rm "$INSTANCES/$A/elsewhere"
run 1 register --repo demo/alpha --apply; has registration-exposed
[[ ! -e "$INSTANCES/$A/elsewhere" ]] || fail 'registered through a link'
not_called generate-runner-token; not_called 'systemctl start act_runner'
# The file is gone but the service still runs with what it loaded: a second
# registration would not replace that one.
running_host; rm "$INSTANCES/$A/.runner"
run 1 register --repo demo/alpha --apply; has instance-running; not_called generate-runner-token
[[ ! -e "$INSTANCES/$A/.runner" ]] || fail 'registered next to a running service'
touch "$FAKE/show-denied"; run 1 register --repo demo/alpha --apply; has instance-running; rm "$FAKE/show-denied"
take_down "$UNIT_A"; run 0 register --repo demo/alpha --apply

# --- preflight --------------------------------------------------------------
ready_host
run 0 preflight --repo demo/alpha --apply; has 'preflight: ok'
called "systemd-analyze verify $UNIT_A"; called 'systemd-run'; called '--slice=actrunners.slice'
called 'systemctl stop aisoft-repo-runner-preflight.service'
not_called 'systemctl start act_runner'; not_called 'systemctl stop act_runner'
FAKE_CPU_MAX='max 100000' run 1 preflight --repo demo/alpha --apply; has limit-not-effective
FAKE_SLICE_WEIGHT=100 run 1 preflight --repo demo/alpha --apply; has limit-not-effective
touch "$FAKE/analyze-fail"; run 1 preflight --repo demo/alpha --apply; has unit-invalid; rm "$FAKE/analyze-fail"
rm "$INSTANCES/$B/.runner"
run 1 preflight --repo demo/beta --apply; has not-registered
run 0 preflight --repo demo/alpha --apply

# --- status: five states, no verdict ----------------------------------------
status_of() { awk -v u="unit=$1" '$1==u{on=1} on&&/state=/{print; exit}' "$TMP/out"; }
running_host
FAKE_UID=1000 run 0 status
[[ "$(status_of "$GLOBAL")" == *state=no-direct-child* ]] || fail 'status: no direct child'
has 'repository=demo/alpha'; has 'repository=(global)'; has 'last_task=41'
has 'child_count=0 other_processes=0 oldest_child_elapsed_seconds=-'
has 'memory_max=max cpu_max=absent'; has 'memory_max=6442450944 cpu_max=800000/100000'
take_down "$UNIT_B"
add_process "$UNIT_A" 5001 "$(state "$UNIT_A" pid)" 77
add_process "$UNIT_A" 5002 5001 70
add_process "$GLOBAL" 5003 1 900
run 0 status
[[ "$(status_of "$UNIT_A")" == *state=step-running* ]] || fail 'status: step running'
[[ "$(status_of "$UNIT_B")" == *state=service-not-running* ]] || fail 'status: service not running'
[[ "$(status_of "$GLOBAL")" == *state=residual-process* ]] || fail 'status: residual process'
has 'child_count=1 other_processes=1 oldest_child_elapsed_seconds=77'
has 'oom=0 oom_kill=0'
rm "$SYS/sys/fs/cgroup$(state "$UNIT_A" cg)/cgroup.procs"
run 0 status
[[ "$(status_of "$UNIT_A")" == *state=evidence-unreadable* ]] || fail 'status: unreadable cgroup'
touch "$FAKE/ps-denied"; run 0 status
[[ "$(status_of "$GLOBAL")" == *state=evidence-unreadable* ]] || fail 'status: unreadable process table'
rm "$FAKE/ps-denied"; touch "$FAKE/journal-denied"; run 0 status; has 'last_task=unreadable'; rm "$FAKE/journal-denied"
# The quiet state is only reported when nothing is missing from the evidence;
# a process that was seen stays reported without the journal.
running_host; run 0 status
has "invocation=$(state "$UNIT_A" inv)"
touch "$FAKE/journal-denied"; add_process "$UNIT_B" 5101 1 900; run 0 status
[[ "$(status_of "$UNIT_A")" == *state=evidence-unreadable* ]] || fail 'status: quiet without a journal'
[[ "$(status_of "$UNIT_B")" == *state=residual-process* ]] || fail 'status: residual hidden by a missing journal'
rm "$FAKE/journal-denied"
printf '5102\n' >>"$SYS/sys/fs/cgroup$(state "$UNIT_A" cg)/cgroup.procs"   # not in the process table
run 0 status
[[ "$(status_of "$UNIT_A")" == *state=evidence-unreadable* ]] || fail 'status: unlisted cgroup member ignored'
has 'child_count=0 other_processes=unreadable'
for word in 空闲 已排空 idle Idle drained; do lacks "$word"; done

# --- start ------------------------------------------------------------------
expect_running() { expect_state "$1" active active; expect_state "$1" enabled enabled; }
# Neither a refusal nor a failure may touch a runner the command was not given.
others_untouched() {
  expect_running "$GLOBAL"; expect_state "$UNIT_B" active ''; expect_state "$UNIT_B" enabled ''
  not_called "$GLOBAL"; not_called "$UNIT_B"; not_called 'systemctl stop'; not_called 'systemctl disable'
}
not_started() { expect_state "$UNIT_A" active ''; not_called 'systemctl start'; not_called 'systemctl enable'; others_untouched; }

new_host; start 1 demo/alpha; has not-prepared; not_started
run 0 prepare --repo demo/alpha --apply; : >"$FAKE/calls"; start 1 demo/alpha; has not-registered; not_started
ready_host; edit_runner "$A" '.labels=["other:host"]'; start 1 demo/alpha; has label-mismatch; not_started
ready_host; echo '# edited by hand' >>"$INSTANCES/$A/config.yaml"; start 1 demo/alpha; has not-prepared; not_started

ready_host; start 0 demo/alpha; has "started: demo/alpha"; lacks 'already running'; expect_running "$UNIT_A"; others_untouched
[[ "$(grep -nF "systemctl enable $UNIT_A" "$FAKE/calls" | cut -d: -f1)" -gt \
  "$(grep -nF "systemctl start $UNIT_A" "$FAKE/calls" | cut -d: -f1)" ]] || fail 'enabled before it was started'
# Again: nothing to do, and an old acceptance is not presented as a current one.
: >"$FAKE/calls"; start 0 demo/alpha; has 'already running: demo/alpha'; has 'not checked now'; lacks 'started:'
not_called 'systemctl start'; not_called 'systemctl enable'; expect_running "$UNIT_A"
# the second repository joins while the first one is working
add_process "$UNIT_A" 6001 "$(state "$UNIT_A" pid)" 3; before="$(state "$UNIT_A" inv)"
start 0 demo/beta; expect_running "$UNIT_B"; not_called "$UNIT_A"; not_called "$GLOBAL"
[[ "$(state "$UNIT_A" inv)" == "$before" ]] || fail 'starting one runner restarted another'

ready_host; touch "$FAKE/start-fail.$UNIT_A"; start 1 demo/alpha; has start-failed
not_called 'systemctl enable'; others_untouched
rm "$FAKE/start-fail.$UNIT_A"; start 0 demo/alpha; expect_running "$UNIT_A"
# Started, but not accepted under its own name and label, or without limits. It
# may already hold a job: left running, never enabled, never stopped.
left_running() { has not-ready; has 'enabled at boot: disabled'; expect_state "$UNIT_A" active active; expect_state "$UNIT_A" enabled ''; not_called 'systemctl enable'; others_untouched; }
ready_host; touch "$FAKE/no-declare"; start 1 demo/alpha; has not-declared; left_running
ready_host; FAKE_DECLARED_LABEL=other start 1 demo/alpha; has not-declared; left_running
ready_host; FAKE_DECLARED_NAME=someone-else start 1 demo/alpha; has not-declared; left_running
ready_host; touch "$FAKE/journal-denied"; start 1 demo/alpha; has not-declared; left_running
ready_host; FAKE_CPU_MAX='max 100000' start 1 demo/alpha; has limit-not-effective; left_running
# The same failure on a runner that was enabled before must not claim otherwise.
running_host; touch "$FAKE/journal-denied"; start 1 demo/alpha; has not-ready
has 'enabled at boot: enabled'; expect_running "$UNIT_A"; not_called 'systemctl stop'; not_called 'systemctl disable'
ready_host; touch "$FAKE/show-denied-after-start"; start 1 demo/alpha; has 'enabled at boot: unreadable'; not_called 'systemctl enable'
# Not knowing the state is no reason to start: the runner may be up already.
for up in ready running; do
  "${up}_host"; touch "$FAKE/show-fails-once"; before="$(state "$UNIT_A" active)$(state "$UNIT_A" inv)$(state "$UNIT_A" enabled)"
  start 1 demo/alpha; has state-unreadable; lacks 'started:'
  not_called 'systemctl start'; not_called 'systemctl enable'; not_called 'systemctl reset-failed'
  [[ "$before" == "$(state "$UNIT_A" active)$(state "$UNIT_A" inv)$(state "$UNIT_A" enabled)" ]] || fail 'changed something it could not read'
done
start 0 demo/alpha; has 'already running: demo/alpha'
# "started" is only said of a new service instance, whatever start returned.
running_host; echo activating >"$FAKE/units/$UNIT_A/active"
start 0 demo/alpha; called "systemctl start $UNIT_A"; has 'already running: demo/alpha'; lacks 'started:'
ready_host; touch "$FAKE/enable-fail"; start 1 demo/alpha; has enable-failed
expect_state "$UNIT_A" active active; expect_state "$UNIT_A" enabled ''
# The next run finishes the job: running and enabled is what start promises.
rm "$FAKE/enable-fail"; start 0 demo/alpha; has 'not checked now'; expect_running "$UNIT_A"
# interrupted between start and enable, then run again
ready_host; touch "$FAKE/kill-after.$UNIT_A"; start 143 demo/alpha
expect_state "$UNIT_A" active active; expect_state "$UNIT_A" enabled ''
start 0 demo/alpha; expect_running "$UNIT_A"; others_untouched

# --- one writer at a time ---------------------------------------------------
# The first run waits for its runner to be accepted; the hook lets it go on.
ready_host; mkfifo "$TMP/hold"; touch "$FAKE/no-declare"
cat >"$FAKE/on-sleep" <<SH
touch "$TMP/waiting"; read -r _ <"$TMP/hold"
source "$FAKE/lib.sh"
echo 'x msg="runner: alpha-$A, with labels: [ubuntu-latest], declare successfully"' >>"$FAKE/journal/\$(field $UNIT_A inv)"
SH
bash "$TOOL" start --repo demo/alpha --apply >"$TMP/first" 2>&1 & first=$!
for _ in $(seq 1 100); do [[ -e "$TMP/waiting" ]] && break; /bin/sleep 0.1; done
[[ -e "$TMP/waiting" ]] || fail 'first run never reached its wait'
for command in prepare register preflight start; do run 1 "$command" --repo demo/beta --apply; has locked; done
echo go >"$TMP/hold"; wait "$first" || fail 'first run failed'; expect_running "$UNIT_A"

# no secret reached any command line, output or file in the last full round
token_nowhere 'whole run'
printf 'PASS: repo-runner\n'
