#!/usr/bin/env bash
# One act_runner per repository on the platform's scm-ci host (Issue #489).
#
# Runs on the runner host itself. Every command that changes something prints
# its plan by default and only acts with --apply:
#
#   bash codex/tools/repo-runner.sh status                       # read-only, no root
#   sudo bash codex/tools/repo-runner.sh prepare --repo OWNER/NAME --apply
#   sudo bash codex/tools/repo-runner.sh register --repo OWNER/NAME --apply
#   sudo bash codex/tools/repo-runner.sh preflight --repos-file F --apply
#   sudo bash codex/tools/repo-runner.sh cutover --repos-file F --drained --apply
#   sudo bash codex/tools/repo-runner.sh retire-shared --repos-file F --accepting --apply
#   sudo bash codex/tools/repo-runner.sh rollback --repos-file F --drained --apply
#
# Disabling and enabling a runner on the Gitea side is a human action in the web
# UI. --drained and --accepting are how the operator states it was done; this
# script cannot see it and never claims a runner is safe to stop on its own.
#
# The registration token lives in one shell variable and one pipe. It is never
# an argument, never written to a file and never printed. The runtime credential
# act_runner stores in .runner is never printed either.
set -euo pipefail
set +x

SHARED_UNIT=act_runner.service
SLICE=actrunners.slice
PREFLIGHT_UNIT=aisoft-repo-runner-preflight.service
RUNNER_USER="${RUNNER_USER:-gitea-runner}"
RUNNER_HOME=/opt/act-runner
INSTANCES="$RUNNER_HOME/instances"
UNIT_DIR=/etc/systemd/system
GITEA_CONFIG=/etc/gitea/app.ini
GITEA_ADDRESS=http://localhost:3000
LABEL_NAME=ubuntu-latest
LABEL="$LABEL_NAME:host"
JOB_TIMEOUT=45m
INSTANCE_CPU=800
INSTANCE_MEMORY_GIB=6
SLICE_CPU=900
SLICE_MEMORY_GIB=11
SLICE_WEIGHT=50
RECHECK_SECONDS=30
START_WAIT_SECONDS=30
# Tests only: a prefix in front of every path this script touches. The paths
# written into units and configs never carry it.
SYSROOT="${REPO_RUNNER_SYSROOT:-}"

APPLY=0 DRAINED=0 ACCEPTING=0 REPO='' REPOS_FILE=''
REPOS=() IDS=()

usage() {
  cat <<'USAGE'
usage: repo-runner.sh COMMAND [options]

  status                                       read-only snapshot, no root needed
  prepare       --repo OWNER/NAME              directories, config, unit, slice
  register      --repo OWNER/NAME              repository-scoped registration
  preflight     --repos-file F                 registrations, unit, effective limits
  cutover       --repos-file F --drained       start the instances
  retire-shared --repos-file F --accepting     stop and disable the shared runner
  rollback      --repos-file F --drained       stop the instances, start the shared runner

  --apply      do it (as root); without it only the plan is printed
  --drained    you disabled the outgoing runner(s) in Gitea, waited for their
               tasks to finish and at least 60 seconds more
  --accepting  you checked in Gitea that every instance is enabled and online

F lists one OWNER/NAME per line; blank lines and # comments are ignored.
USAGE
}

say() { printf '[repo-runner] %s\n' "$*"; }
plan() { printf '[plan] %s\n' "$*"; }
# Every refusal starts with a fixed code so it can be searched for and tested.
die() { local code="$1"; shift; printf '[repo-runner] ERROR %s: %s\n' "$code" "$*" >&2; exit 1; }
bad_usage() { printf '%s\n' "$*" >&2; usage >&2; exit 2; }

# --- repository names and instance ids ---------------------------------------
valid_repo() {
  local owner name
  [[ "$1" =~ ^[A-Za-z0-9][A-Za-z0-9_.-]*/[A-Za-z0-9_.-]+$ ]] || return 1
  owner="${1%%/*}" name="${1#*/}"
  # Gitea allows no consecutive or trailing separators in an owner name.
  [[ ! "$owner" =~ [_.-][_.-] && ! "$owner" =~ [_.-]$ ]] || return 1
  [[ "$name" != . && "$name" != .. ]]
}

# Six hex digits instead of the readable name, because the path is not free: a
# job's RUNNER_TEMP is <workdir_parent>/<16 hex>/tmp, test databases put their
# Unix socket below it, and a socket path holds 107 bytes. The readable name is
# in the unit's drop-in and in the runner name shown by Gitea.
instance_id() {
  local lower
  lower="$(printf '%s' "$1" | tr '[:upper:]' '[:lower:]')"
  if command -v sha256sum >/dev/null; then
    printf '%s' "$lower" | sha256sum | cut -c1-6
  else
    printf '%s' "$lower" | shasum -a 256 | cut -c1-6
  fi
}
unit_of() { printf 'act_runner@%s.service' "$1"; }
runner_name() { printf '%s-%s' "${1#*/}" "$2"; }
dropin_of() { printf '%s/act_runner@%s.service.d/10-repository.conf' "$UNIT_DIR" "$1"; }

load_repos_file() {
  local line repo id seen=' '
  [[ -f "$REPOS_FILE" && -r "$REPOS_FILE" ]] || bad_usage "repos file is not readable: $REPOS_FILE"
  while IFS= read -r line || [[ -n "$line" ]]; do
    line="${line%%#*}"
    repo="$(printf '%s' "$line" | sed 's/^[[:space:]]*//; s/[[:space:]]*$//')"
    [[ -n "$repo" ]] || continue
    valid_repo "$repo" || bad_usage "invalid repository in $REPOS_FILE: $repo"
    id="$(instance_id "$repo")"
    case "$seen" in *" $id "*) bad_usage "duplicate repository or instance id: $repo" ;; esac
    seen="$seen$id "
    REPOS+=("$repo") IDS+=("$id")
  done <"$REPOS_FILE"
  ((${#REPOS[@]} > 0)) || bad_usage "no repository in $REPOS_FILE"
}

# --- content of managed files --------------------------------------------------
render_config() {
  cat <<YAML
# managed by repo-runner.sh (#489)
runner:
  file: $INSTANCES/$1/.runner
  capacity: 1
  timeout: $JOB_TIMEOUT
  labels:
    - "$LABEL"
cache:
  dir: $INSTANCES/$1/cache
host:
  workdir_parent: $INSTANCES/$1/w
YAML
}

render_unit() {
  cat <<UNIT
# managed by repo-runner.sh (#489)
[Unit]
Description=Gitea Act Runner, repository instance %i
After=network.target gitea.service

[Service]
Type=simple
User=$RUNNER_USER
WorkingDirectory=$INSTANCES/%i
ExecStart=/usr/local/bin/act_runner daemon -c $INSTANCES/%i/config.yaml
Restart=always
RestartSec=2s
Slice=$SLICE
CPUQuota=$INSTANCE_CPU%
MemoryMax=${INSTANCE_MEMORY_GIB}G
Environment=PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
Environment=HOME=$RUNNER_HOME

[Install]
WantedBy=multi-user.target
UNIT
}

render_slice() {
  cat <<UNIT
# managed by repo-runner.sh (#489)
[Unit]
Description=All repository act_runner instances

[Slice]
CPUQuota=$SLICE_CPU%
MemoryMax=${SLICE_MEMORY_GIB}G
CPUWeight=$SLICE_WEIGHT
UNIT
}

# systemd ignores sections starting with X-. World-readable on purpose: status
# lists the instances from here because $RUNNER_HOME is closed to other users.
render_dropin() {
  cat <<UNIT
# managed by repo-runner.sh (#489)
[X-AISoft]
Repository=$1
UNIT
}

# --- host access ---------------------------------------------------------------
# Everything below $RUNNER_HOME is done as the runner user: jobs run as that
# user and could plant a symlink there for root to follow.
as_runner() { runuser -u "$RUNNER_USER" -- "$@"; }

begin_apply() {
  [[ "$(id -u)" == 0 ]] || die need-root 'run --apply as root'
  id "$RUNNER_USER" >/dev/null 2>&1 || die no-runner-user "$RUNNER_USER does not exist"
  # The caller's directory may be closed to the users we switch to.
  cd /
  exec 9>"$SYSROOT/run/aisoft-repo-runner.lock"
  flock -n 9 || die locked 'another repo-runner.sh is running'
}

write_root_file() { # path content
  local path="$SYSROOT$1" content="$2"
  if [[ -f "$path" ]] && printf '%s\n' "$content" | cmp -s - "$path"; then
    say "unchanged $1"
    return 0
  fi
  mkdir -p "$(dirname "$path")"
  printf '%s\n' "$content" >"$path.new"
  chmod 644 "$path.new"
  mv -f "$path.new" "$path"
  say "wrote $1"
}

write_runner_file() { # path content
  local path="$SYSROOT$1" content="$2"
  if printf '%s\n' "$content" | as_runner cmp -s - "$path"; then
    say "unchanged $1"
    return 0
  fi
  printf '%s\n' "$content" | as_runner tee "$path.new" >/dev/null
  as_runner chmod 640 "$path.new"
  as_runner mv -f "$path.new" "$path"
  say "wrote $1"
}

same_file() { [[ -f "$SYSROOT$1" ]] && printf '%s\n' "$2" | cmp -s - "$SYSROOT$1"; }
bound_repository() { sed -n 's/^Repository=//p' "$SYSROOT$(dropin_of "$1")" 2>/dev/null || true; }

# --- evidence --------------------------------------------------------------------
# U_*: what systemd says about a unit. Empty U_ACTIVE means it could not be read.
unit_load() {
  local out key value
  U_ACTIVE='' U_SUB='' U_PID='' U_INV='' U_CGROUP='' U_RESTARTS='' U_ENABLED=''
  out="$(systemctl show "$1" -p ActiveState -p SubState -p MainPID -p InvocationID \
    -p ControlGroup -p NRestarts -p UnitFileState 2>/dev/null)" || return 0
  while IFS='=' read -r key value; do
    case "$key" in
      ActiveState) U_ACTIVE="$value" ;;
      SubState) U_SUB="$value" ;;
      MainPID) U_PID="$value" ;;
      InvocationID) U_INV="$value" ;;
      ControlGroup) U_CGROUP="$value" ;;
      NRestarts) U_RESTARTS="$value" ;;
      UnitFileState) U_ENABLED="$value" ;;
    esac
  done <<<"$out"
}

# Lines the daemon itself logged during one run of the service. Filtering on the
# main PID keeps out anything a job writes to the journal from the same cgroup.
daemon_log() { # invocation pid
  local lines
  [[ "$1" =~ ^[0-9a-f]{32}$ && "$2" =~ ^[1-9][0-9]*$ ]] || return 1
  lines="$(journalctl "_SYSTEMD_INVOCATION_ID=$1" "_PID=$2" -o short-iso --no-pager 2>/dev/null)" || return 1
  lines="$(printf '%s\n' "$lines" | grep -v '^-- ' || true)"
  # A running daemon has always logged something; nothing means "not allowed".
  [[ -n "$lines" ]] || return 1
  printf '%s\n' "$lines"
}

# E_TASK is the last claimed task id, "none", or "unreadable".
last_claim() { # invocation pid
  local lines line
  E_TASK=unreadable E_TASK_REPO='' E_TASK_AT=''
  lines="$(daemon_log "$1" "$2")" || return 0
  line="$(printf '%s\n' "$lines" | grep -E 'task [0-9]+ repo is [^ ]+' | tail -1 || true)"
  if [[ -z "$line" ]]; then E_TASK=none; return 0; fi
  E_TASK="$(printf '%s\n' "$line" | sed -E 's/.*task ([0-9]+) repo is .*/\1/')"
  E_TASK_REPO="$(printf '%s\n' "$line" | sed -E 's/.*task [0-9]+ repo is ([^ ]+).*/\1/')"
  E_TASK_AT="${line%% *}"
}

# E_STATE is one of five. "no-direct-child" is the quietest one and still not a
# verdict: a job between two steps looks exactly the same.
evidence() { # unit
  local procs table counts main_seen
  E_STATE=evidence-unreadable E_CHILDREN='' E_OTHERS='' E_OLDEST=''
  E_TASK=unreadable E_TASK_REPO='' E_TASK_AT=''
  unit_load "$1"
  [[ -n "$U_ACTIVE" ]] || return 0
  if [[ "$U_ACTIVE" != active ]]; then
    E_STATE=service-not-running E_TASK=none
    return 0
  fi
  last_claim "$U_INV" "$U_PID"
  [[ "$U_PID" =~ ^[1-9][0-9]*$ && "$U_CGROUP" == /* ]] || return 0
  procs="$(cat "$SYSROOT/sys/fs/cgroup$U_CGROUP/cgroup.procs" 2>/dev/null)" || return 0
  table="$(ps -eo pid=,ppid=,etimes= 2>/dev/null)" || return 0
  counts="$(printf '%s\n--\n%s\n' "$procs" "$table" | awk -v main="$U_PID" '
    $0 == "--" { in_table = 1; next }
    !in_table { if ($1 != "") member[$1] = 1; next }
    NF < 3 { next }
    $1 == main { if ($1 in member) seen = 1; next }
    $2 == main { children++; if ($3 + 0 > oldest) oldest = $3 + 0; next }
    $1 in member { others++ }
    END { print children + 0, others + 0, oldest + 0, seen + 0 }')"
  read -r E_CHILDREN E_OTHERS E_OLDEST main_seen <<<"$counts"
  if [[ "$main_seen" != 1 ]]; then E_CHILDREN='' E_OTHERS='' E_OLDEST=''; return 0; fi
  ((E_CHILDREN > 0)) || E_OLDEST=-
  if ((E_CHILDREN > 0)); then E_STATE=step-running
  elif ((E_OTHERS > 0)); then E_STATE=residual-process
  else E_STATE=no-direct-child
  fi
}

describe_state() {
  case "$1" in
    service-not-running) printf '服务未运行' ;;
    evidence-unreadable) printf '证据不可读' ;;
    no-direct-child) printf '没有直接子进程' ;;
    residual-process) printf '有残留进程' ;;
    step-running) printf '有任务在跑' ;;
  esac
}

# "absent" is an answer, not a failed read: without any CPU setting systemd does
# not enable the cpu controller and the kernel offers no cpu.max at all.
cgroup_value() { # cgroup file
  local value dir="$SYSROOT/sys/fs/cgroup$1"
  [[ "$1" == /* && -r "$dir/cgroup.procs" ]] || { printf 'unreadable'; return 0; }
  [[ -e "$dir/$2" ]] || { printf 'absent'; return 0; }
  value="$(cat "$dir/$2" 2>/dev/null)" || { printf 'unreadable'; return 0; }
  printf '%s' "$value"
}
memory_event() { # cgroup key
  local value
  value="$(cgroup_value "$1" memory.events | awk -v key="$2" '$1 == key { print $2 }')"
  printf '%s' "${value:-unreadable}"
}

# --- checks shared by several commands -------------------------------------------
require_prepared() { # repo id
  local bound
  bound="$(bound_repository "$2")"
  [[ -n "$bound" ]] || die not-prepared "$1 has no instance; run prepare first"
  [[ "$bound" == "$1" ]] || die instance-conflict "instance $2 belongs to $bound, not $1"
  if same_file "$UNIT_DIR/act_runner@.service" "$(render_unit)" \
    && same_file "$UNIT_DIR/$SLICE" "$(render_slice)" \
    && render_config "$2" | as_runner cmp -s - "$SYSROOT$INSTANCES/$2/config.yaml"; then
    return 0
  fi
  die not-prepared "files of $1 differ from what this version writes; run prepare again"
}

# .runner says which name, server and labels were registered. Its repository
# scope is not in the file; that is fixed by the token this script asked for,
# and by the instance being bound to one repository.
require_registered() { # repo id
  local file="$SYSROOT$INSTANCES/$2/.runner" name address labels
  as_runner test -f "$file" || die not-registered "$1 has no .runner; run register first"
  name="$(as_runner jq -er .name "$file" 2>/dev/null)" || die registration-unreadable "$1: no name in .runner"
  address="$(as_runner jq -er .address "$file" 2>/dev/null)" || die registration-unreadable "$1: no address in .runner"
  labels="$(as_runner jq -er '.labels | join(",")' "$file" 2>/dev/null)" \
    || die registration-unreadable "$1: no labels in .runner"
  [[ "$name" == "$(runner_name "$1" "$2")" ]] || die name-mismatch "$1 is registered as $name"
  [[ "$address" == "$GITEA_ADDRESS" ]] || die address-mismatch "$1 is registered at $address"
  [[ "$labels" == "$LABEL" ]] || die label-mismatch "$1 has labels $labels, expected $LABEL"
}

require_all_registered() {
  local i
  for ((i = 0; i < ${#REPOS[@]}; i++)); do
    require_prepared "${REPOS[i]}" "${IDS[i]}"
    require_registered "${REPOS[i]}" "${IDS[i]}"
  done
}

# An instance that runs, or would after a reboot, but is not in the list would
# keep claiming tasks behind the operator's back.
require_no_unlisted_instance() {
  local dropin id known i
  for dropin in "$SYSROOT$UNIT_DIR"/act_runner@*.service.d/10-repository.conf; do
    [[ -f "$dropin" ]] || continue
    id="${dropin##*/act_runner@}" id="${id%%.service.d/*}" known=0
    for ((i = 0; i < ${#IDS[@]}; i++)); do [[ "${IDS[i]}" != "$id" ]] || known=1; done
    ((known == 0)) || continue
    unit_load "$(unit_of "$id")"
    [[ "$U_ACTIVE" =~ ^(inactive|failed)$ && "$U_ENABLED" != enabled ]] \
      || die unlisted-instance "$(bound_repository "$id") ($id) is active or enabled but not in $REPOS_FILE"
  done
}

expect_limit() { # what actual expected
  [[ "$2" == "$3" ]] || { printf '[repo-runner] ERROR limit-not-effective: %s is "%s", expected "%s"\n' "$1" "$2" "$3" >&2; return 1; }
}
check_limits() { # cgroup of a member service
  local bad=0
  [[ "$1" == "/$SLICE/"* ]] || { printf '[repo-runner] ERROR limit-not-effective: cgroup %s is outside %s\n' "$1" "$SLICE" >&2; return 1; }
  expect_limit cpu.max "$(cgroup_value "$1" cpu.max)" "${INSTANCE_CPU}000 100000" || bad=1
  expect_limit memory.max "$(cgroup_value "$1" memory.max)" "$((INSTANCE_MEMORY_GIB * 1024 * 1024 * 1024))" || bad=1
  expect_limit "$SLICE cpu.max" "$(cgroup_value "/$SLICE" cpu.max)" "${SLICE_CPU}000 100000" || bad=1
  expect_limit "$SLICE memory.max" "$(cgroup_value "/$SLICE" memory.max)" "$((SLICE_MEMORY_GIB * 1024 * 1024 * 1024))" || bad=1
  expect_limit "$SLICE cpu.weight" "$(cgroup_value "/$SLICE" cpu.weight)" "$SLICE_WEIGHT" || bad=1
  ((bad == 0))
}

# Running, and accepted by Gitea under the expected name and label. The daemon
# logs this line once per start, after the server acknowledged it.
wait_declared() { # unit name-or-empty
  local waited=0 pattern lines
  pattern="labels: [$LABEL_NAME], declare successfully"
  while :; do
    unit_load "$1"
    if [[ "$U_ACTIVE" == active ]] && lines="$(daemon_log "$U_INV" "$U_PID")"; then
      lines="$(printf '%s\n' "$lines" | grep -F -- "$pattern" || true)"
      if [[ -n "$lines" ]] && { [[ -z "$2" ]] || grep -Fq -- "runner: $2," <<<"$lines"; }; then return 0; fi
    fi
    ((waited < START_WAIT_SECONDS)) || break
    sleep 1 9>&-
    waited=$((waited + 1))
  done
  printf '[repo-runner] ERROR not-declared: %s is %s and did not declare label %s within %ss\n' \
    "$1" "${U_ACTIVE:-unreadable}" "$LABEL_NAME" "$START_WAIT_SECONDS" >&2
  return 1
}
check_instance() { # repo id
  wait_declared "$(unit_of "$2")" "$(runner_name "$1" "$2")" && check_limits "$U_CGROUP"
}

# Two readings, RECHECK_SECONDS apart, of units that must have stopped claiming.
# Gitea may still hand a task to a request that was in flight when the runner was
# disabled, so one quiet reading proves nothing; see spec D2.
S_UNIT=() S_TASK=() S_INV=() S_PID=()
require_quiet() { # unit reading
  evidence "$1"
  [[ "$E_STATE" != no-direct-child || "$E_TASK" == unreadable ]] || return 0
  [[ "$E_STATE" != no-direct-child ]] || E_STATE=evidence-unreadable
  die "$E_STATE" "$1, reading $2: $(describe_state "$E_STATE"); nothing was changed"
}
require_converged() { # unit...
  local unit i
  S_UNIT=() S_TASK=() S_INV=() S_PID=()
  for unit in "$@"; do
    require_quiet "$unit" 1
    S_UNIT+=("$unit") S_TASK+=("$E_TASK") S_INV+=("$U_INV") S_PID+=("$U_PID")
  done
  say "first reading is quiet; reading again in ${RECHECK_SECONDS}s"
  sleep "$RECHECK_SECONDS" 9>&-
  for ((i = 0; i < ${#S_UNIT[@]}; i++)); do
    require_quiet "${S_UNIT[i]}" 2
    [[ "$U_INV" == "${S_INV[i]}" && "$U_PID" == "${S_PID[i]}" ]] \
      || die service-restarted "${S_UNIT[i]} restarted between the two readings; nothing was changed"
    [[ "$E_TASK" == "${S_TASK[i]}" ]] \
      || die late-claim "${S_UNIT[i]} claimed task $E_TASK between the two readings; nothing was changed"
  done
}

# Stop and disable a unit that require_converged has just read.
stop_converged() { # index into S_*
  local unit="${S_UNIT[$1]}"
  stop_and_disable "$unit"
  last_claim "${S_INV[$1]}" "${S_PID[$1]}"
  [[ "$E_TASK" == "${S_TASK[$1]}" ]] \
    || die late-claim "$unit is stopped, but its last task went from ${S_TASK[$1]} to $E_TASK; check that run in Gitea before going on"
}
stop_and_disable() { # unit
  systemctl stop "$1" || die stop-failed "$1 did not stop; nothing after it was attempted"
  unit_load "$1"
  [[ "$U_ACTIVE" == inactive || "$U_ACTIVE" == failed ]] \
    || die stop-failed "$1 is ${U_ACTIVE:-unreadable} after stop; nothing after it was attempted"
  systemctl disable "$1" || die disable-failed "$1 is stopped but still enabled; run the same command again"
  say "stopped and disabled $1"
}

# --- commands ----------------------------------------------------------------------
cmd_status() {
  local dropin id
  print_status "$SHARED_UNIT" '(shared)'
  for dropin in "$SYSROOT$UNIT_DIR"/act_runner@*.service.d/10-repository.conf; do
    [[ -f "$dropin" ]] || continue
    id="${dropin##*/act_runner@}" id="${id%%.service.d/*}"
    print_status "$(unit_of "$id")" "$(bound_repository "$id")"
  done
  printf '%s\n' '以上是本机此刻的快照，不能据此停服务。停服务前须先在 Gitea 侧禁用，再做收敛核验。'
}
print_status() { # unit repository
  evidence "$1"
  printf 'unit=%s repository=%s\n' "$1" "$2"
  printf '  state=%s %s\n' "$E_STATE" "$(describe_state "$E_STATE")"
  printf '  service=%s/%s enabled=%s main_pid=%s restarts=%s\n' "${U_ACTIVE:-unreadable}" "${U_SUB:--}" \
    "${U_ENABLED:--}" "${U_PID:--}" "${U_RESTARTS:--}"
  [[ "$U_ACTIVE" == active ]] || return 0
  printf '  child_count=%s other_processes=%s oldest_child_elapsed_seconds=%s\n' \
    "${E_CHILDREN:-unreadable}" "${E_OTHERS:-unreadable}" "${E_OLDEST:-unreadable}"
  printf '  last_task=%s last_task_repository=%s claimed_at=%s\n' "$E_TASK" "${E_TASK_REPO:--}" "${E_TASK_AT:--}"
  printf '  memory_current=%s memory_peak=%s memory_max=%s cpu_max=%s oom=%s oom_kill=%s\n' \
    "$(cgroup_value "$U_CGROUP" memory.current)" "$(cgroup_value "$U_CGROUP" memory.peak)" \
    "$(cgroup_value "$U_CGROUP" memory.max)" "$(cgroup_value "$U_CGROUP" cpu.max | tr ' ' /)" \
    "$(memory_event "$U_CGROUP" oom)" "$(memory_event "$U_CGROUP" oom_kill)"
}

cmd_prepare() {
  local id bound
  id="$(instance_id "$REPO")"
  plan "instance=$id"
  plan "repository $REPO, unit $(unit_of "$id"), runner name $(runner_name "$REPO" "$id")"
  plan "directories $INSTANCES/$id/{w,cache} owned by $RUNNER_USER"
  plan "config $INSTANCES/$id/config.yaml, unit template, $SLICE, drop-in; daemon-reload"
  plan 'no registration, no start'
  ((APPLY)) || return 0
  begin_apply
  bound="$(bound_repository "$id")"
  [[ -z "$bound" || "$bound" == "$REPO" ]] || die instance-conflict "instance $id already belongs to $bound"
  umask 027
  as_runner mkdir -p "$SYSROOT$INSTANCES/$id/w" "$SYSROOT$INSTANCES/$id/cache"
  write_runner_file "$INSTANCES/$id/config.yaml" "$(render_config "$id")"
  umask 022
  write_root_file "$UNIT_DIR/act_runner@.service" "$(render_unit)"
  write_root_file "$UNIT_DIR/$SLICE" "$(render_slice)"
  write_root_file "$(dropin_of "$id")" "$(render_dropin "$REPO")"
  # Always, not only after a write: an interrupted run may have written and not reloaded.
  systemctl daemon-reload
  say "prepared $REPO as $id"
}

cmd_register() {
  local id name token output rc=0
  id="$(instance_id "$REPO")" name="$(runner_name "$REPO" "$id")"
  plan "instance=$id"
  plan "fetch a registration token scoped to $REPO on this host and pipe it to act_runner register"
  plan "register as $name with label $LABEL; .runner stays mode 600; no start"
  ((APPLY)) || return 0
  begin_apply
  require_prepared "$REPO" "$id"
  # act_runner would read the token as the answer to "overwrite? [y/N]".
  if as_runner test -e "$SYSROOT$INSTANCES/$id/.runner"; then
    require_registered "$REPO" "$id"
    as_runner chmod 600 "$SYSROOT$INSTANCES/$id/.runner"
    say "$REPO is already registered as $name"
    return 0
  fi
  token="$(runuser -u git -- gitea --config "$GITEA_CONFIG" actions generate-runner-token --scope "$REPO" 2>/dev/null)" \
    || die token-unavailable "gitea could not issue a token for $REPO; for its reason run: sudo -u git gitea --config $GITEA_CONFIG actions generate-runner-token --scope $REPO >/dev/null"
  [[ "$token" =~ ^[A-Za-z0-9]{40}$ ]] || { unset token; die token-unavailable 'gitea did not answer with exactly one token'; }
  umask 077
  # printf is a builtin, so the token never becomes an argument of a process.
  output="$(printf '%s\n' "$token" | runuser -u "$RUNNER_USER" -- env "HOME=$RUNNER_HOME" \
    timeout 60 act_runner register -c "$INSTANCES/$id/config.yaml" \
    --instance "$GITEA_ADDRESS" --name "$name" 2>&1)" || rc=$?
  printf '%s\n' "${output//"$token"/<redacted>}"
  unset token output
  ((rc == 0)) || die registration-failed "act_runner register exited $rc; if Gitea now lists an offline $name, remove it before retrying"
  require_registered "$REPO" "$id"
  as_runner chmod 600 "$SYSROOT$INSTANCES/$id/.runner"
  say "registered $REPO as $name"
}

cmd_preflight() {
  local i ok=1
  plan "check that ${#REPOS[@]} instances are prepared and registered: ${REPOS[*]}"
  plan 'verify the unit with systemd-analyze'
  plan "start $PREFLIGHT_UNIT in $SLICE with the instance limits, read the limits back, stop it"
  ((APPLY)) || return 0
  begin_apply
  require_all_registered
  require_no_unlisted_instance
  for ((i = 0; i < ${#IDS[@]}; i++)); do
    systemd-analyze verify "$(unit_of "${IDS[i]}")" || die unit-invalid "$(unit_of "${IDS[i]}")"
  done
  trap 'systemctl stop "$PREFLIGHT_UNIT" >/dev/null 2>&1 || true' EXIT
  systemctl stop "$PREFLIGHT_UNIT" >/dev/null 2>&1 || true
  systemd-run --quiet --collect --unit="$PREFLIGHT_UNIT" --slice="$SLICE" \
    -p "CPUQuota=$INSTANCE_CPU%" -p "MemoryMax=${INSTANCE_MEMORY_GIB}G" /usr/bin/sleep 120 \
    || die limit-not-effective 'the probe service did not start'
  unit_load "$PREFLIGHT_UNIT"
  check_limits "$U_CGROUP" || ok=0
  systemctl stop "$PREFLIGHT_UNIT" >/dev/null 2>&1 || true
  trap - EXIT
  ((ok)) || exit 1
  say "preflight: ok, ${#REPOS[@]} instances registered and limits effective"
}

cmd_cutover() {
  local i unit started=''
  plan "require --drained: the shared runner is disabled in Gitea and its tasks have ended"
  plan "check registrations, then read $SHARED_UNIT twice, ${RECHECK_SECONDS}s apart"
  plan "start and enable, one after another: ${REPOS[*]}"
  plan "on the first failure stop there; $SHARED_UNIT is not touched either way"
  ((APPLY)) || return 0
  ((DRAINED)) || bad_usage 'cutover --apply needs --drained'
  begin_apply
  require_all_registered
  require_no_unlisted_instance
  unit_load "$SHARED_UNIT"
  if [[ "$U_ACTIVE" =~ ^(inactive|failed)$ && "$U_ENABLED" == disabled ]]; then
    say "$SHARED_UNIT is already retired, nothing to drain"
  elif [[ "$U_ACTIVE" == active ]]; then
    require_converged "$SHARED_UNIT"
  else
    die shared-unexpected "$SHARED_UNIT is ${U_ACTIVE:-unreadable} and ${U_ENABLED:-unreadable}, neither running nor retired"
  fi
  for ((i = 0; i < ${#REPOS[@]}; i++)); do
    unit="$(unit_of "${IDS[i]}")"
    if ! start_instance "$unit" "${REPOS[i]}" "${IDS[i]}"; then
      printf '[repo-runner] stopped at %s\n' "${REPOS[i]}" >&2
      printf '[repo-runner]   running: %s\n' "${started:-none}" >&2
      printf '[repo-runner]   not attempted: %s\n' "$(join_from $((i + 1)))" >&2
      printf '[repo-runner]   the shared runner was not touched; tasks of repositories without an instance wait in the queue\n' >&2
      exit 1
    fi
    started="${started:+$started }${REPOS[i]}"
  done
  say "all ${#REPOS[@]} instances run. Check in Gitea that each is online and enabled, then run retire-shared"
}
join_from() {
  local i out=''
  for ((i = $1; i < ${#REPOS[@]}; i++)); do out="${out:+$out }${REPOS[i]}"; done
  printf '%s' "${out:-none}"
}
start_instance() { # unit repo id
  unit_load "$1"
  if [[ "$U_ACTIVE" != active ]]; then
    systemctl reset-failed "$1" >/dev/null 2>&1 || true
    systemctl start "$1" || { printf '[repo-runner] ERROR start-failed: %s\n' "$1" >&2; return 1; }
  fi
  check_instance "$2" "$3" || return 1
  # Enabled last, so a reboot never brings up an instance that failed its checks.
  [[ "$U_ENABLED" == enabled ]] || systemctl enable "$1" \
    || { printf '[repo-runner] ERROR enable-failed: %s\n' "$1" >&2; return 1; }
  say "running: $2 ($1)"
}

cmd_retire_shared() {
  local i
  plan 'require --accepting: every instance is enabled and online in Gitea, and repositories with work had it claimed'
  plan "check every instance, then read $SHARED_UNIT twice, ${RECHECK_SECONDS}s apart"
  plan "stop and disable $SHARED_UNIT; its files stay"
  ((APPLY)) || return 0
  ((ACCEPTING)) || bad_usage 'retire-shared --apply needs --accepting'
  begin_apply
  require_all_registered
  require_no_unlisted_instance
  for ((i = 0; i < ${#REPOS[@]}; i++)); do
    unit_load "$(unit_of "${IDS[i]}")"
    [[ "$U_ACTIVE" == active && "$U_ENABLED" == enabled ]] \
      || die instance-not-running "${REPOS[i]} is ${U_ACTIVE:-unreadable} and ${U_ENABLED:-not enabled}; $SHARED_UNIT stays"
    check_instance "${REPOS[i]}" "${IDS[i]}" || die instance-not-ready "${REPOS[i]}; $SHARED_UNIT stays"
    last_claim "$U_INV" "$U_PID"
    say "${REPOS[i]}: last_task=$E_TASK since its start"
  done
  unit_load "$SHARED_UNIT"
  case "$U_ACTIVE" in
    active) require_converged "$SHARED_UNIT"; stop_converged 0 ;;
    inactive|failed)
      if [[ "$U_ENABLED" == disabled ]]; then say "$SHARED_UNIT is already retired"; return 0; fi
      stop_and_disable "$SHARED_UNIT" ;;
    *) die shared-unexpected "$SHARED_UNIT is ${U_ACTIVE:-unreadable}" ;;
  esac
  say "$SHARED_UNIT is retired; only the instances start after a reboot"
}

cmd_rollback() {
  local i unit running=()
  plan 'require --drained: every instance is disabled in Gitea and its tasks have ended'
  plan "read every running instance twice, ${RECHECK_SECONDS}s apart"
  plan "stop and disable, one after another: ${REPOS[*]}"
  plan "enable and start $SHARED_UNIT; enabling it in Gitea again is yours"
  ((APPLY)) || return 0
  ((DRAINED)) || bad_usage 'rollback --apply needs --drained'
  begin_apply
  require_no_unlisted_instance
  for ((i = 0; i < ${#IDS[@]}; i++)); do
    unit="$(unit_of "${IDS[i]}")"
    unit_load "$unit"
    [[ -n "$U_ACTIVE" ]] || die evidence-unreadable "$unit"
    [[ "$U_ACTIVE" != active ]] || running+=("$unit")
  done
  if ((${#running[@]} > 0)); then
    require_converged "${running[@]}"
    for ((i = 0; i < ${#running[@]}; i++)); do stop_converged "$i"; done
  fi
  # What was not running may still be enabled or waiting for a restart.
  for ((i = 0; i < ${#IDS[@]}; i++)); do
    unit="$(unit_of "${IDS[i]}")"
    unit_load "$unit"
    if [[ "$U_ACTIVE" != inactive || "$U_ENABLED" == enabled ]]; then stop_and_disable "$unit"; fi
  done
  systemctl enable "$SHARED_UNIT" || die enable-failed "$SHARED_UNIT; all instances are stopped, run rollback again"
  unit_load "$SHARED_UNIT"
  if [[ "$U_ACTIVE" != active ]]; then
    systemctl reset-failed "$SHARED_UNIT" >/dev/null 2>&1 || true
    systemctl start "$SHARED_UNIT" \
      || die start-failed "$SHARED_UNIT; all instances are stopped and tasks wait in the queue, run rollback again"
  fi
  wait_declared "$SHARED_UNIT" '' || die shared-not-ready "$SHARED_UNIT; all instances are stopped and tasks wait in the queue"
  say "$SHARED_UNIT is running. It claims nothing until you enable it in Gitea; then check that it claims a task"
}

# --- arguments ------------------------------------------------------------------------
(($# > 0)) || bad_usage 'missing command'
COMMAND="$1"
shift
while (($# > 0)); do
  case "$1" in
    --apply) APPLY=1 ;;
    --drained) DRAINED=1 ;;
    --accepting) ACCEPTING=1 ;;
    --repo|--repos-file)
      (($# > 1)) || bad_usage "$1 needs a value"
      if [[ "$1" == --repo ]]; then REPO="$2"; else REPOS_FILE="$2"; fi
      shift ;;
    -h|--help) usage; exit 0 ;;
    *) bad_usage "unknown argument: $1" ;;
  esac
  shift
done

case "$COMMAND" in
  prepare|register)
    [[ -n "$REPO" && -z "$REPOS_FILE" && "$DRAINED$ACCEPTING" == 00 ]] || bad_usage "$COMMAND takes --repo and --apply"
    valid_repo "$REPO" || bad_usage "invalid repository: $REPO" ;;
  preflight|cutover|retire-shared|rollback)
    [[ -n "$REPOS_FILE" && -z "$REPO" ]] || bad_usage "$COMMAND needs --repos-file"
    case "$COMMAND" in
      preflight) ((DRAINED + ACCEPTING == 0)) || bad_usage 'preflight takes neither --drained nor --accepting' ;;
      retire-shared) ((DRAINED == 0)) || bad_usage 'retire-shared takes --accepting, not --drained' ;;
      *) ((ACCEPTING == 0)) || bad_usage "$COMMAND takes --drained, not --accepting" ;;
    esac
    load_repos_file ;;
  status)
    [[ -z "$REPO$REPOS_FILE" && "$APPLY$DRAINED$ACCEPTING" == 000 ]] || bad_usage 'status takes no options' ;;
  -h|--help|help) usage; exit 0 ;;
  *) bad_usage "unknown command: $COMMAND" ;;
esac

case "$COMMAND" in
  status) cmd_status ;;
  prepare) cmd_prepare ;;
  register) cmd_register ;;
  preflight) cmd_preflight ;;
  cutover) cmd_cutover ;;
  retire-shared) cmd_retire_shared ;;
  rollback) cmd_rollback ;;
esac
