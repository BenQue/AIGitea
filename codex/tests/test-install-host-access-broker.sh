#!/usr/bin/env bash
# Cover the source provenance output and the staleness gate (#162).
#
# Every case builds a throwaway checkout and, where a remote is needed, a local
# bare repository to push into. Nothing here touches the network: the failure
# this guards against was 'fetched but never fast-forwarded', which is entirely
# a property of refs already on disk.
set -euo pipefail

ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf -- "$TMP"' EXIT

fail() {
  printf 'FAIL: %s\n' "$1" >&2
  exit 1
}

expected_operations="$(
  python3 -c 'import json,sys; print(len(json.load(open(sys.argv[1]))["operations"]))' \
    "$ROOT/codex/config/host-access-broker.json"
)"

# Exactly the sources install-host-access-broker.sh reads. Copying more would
# hide a missing source; copying less would make the installer fail for the
# wrong reason. The second argument picks another version's checkout.
make_source_tree() {
  local dest="$1" ROOT="${2:-$ROOT}"
  mkdir -p "$dest/codex/runtime" "$dest/codex/config" "$dest/codex/tools" \
    "$dest/codex/lib"
  cp "$ROOT/codex/install-host-access-broker.sh" "$dest/codex/"
  cp "$ROOT/codex/lib/install-source-guard.sh" "$dest/codex/lib/"
  cp -R "$ROOT/codex/runtime/aisoft_host_access" "$dest/codex/runtime/"
  cp -R "$ROOT/codex/runtime/aisoft_gitea_governance" "$dest/codex/runtime/"
  cp "$ROOT/codex/runtime/aisoft_change_name.py" "$dest/codex/runtime/"
  cp "$ROOT/codex/runtime/aisoft_worktree_owner.py" "$dest/codex/runtime/"
  cp "$ROOT/codex/runtime/aisoft_main_integration.py" "$dest/codex/runtime/"
  cp "$ROOT/codex/config/host-access-broker.json" "$dest/codex/config/"
  cp "$ROOT/codex/config/gitea-governance.json" "$dest/codex/config/"
  cp "$ROOT/codex/config/gitea-labels.json" "$dest/codex/config/"
  cp "$ROOT/codex/tools/host-access-broker.sh" "$dest/codex/tools/"
  cp "$ROOT/codex/tools/git-credential-aisoft-host.sh" "$dest/codex/tools/"
  cp "$ROOT/codex/tools/bootstrap-gitea-service-account.sh" "$dest/codex/tools/"
  cp "$ROOT/codex/tools/rotate-gitea-service-account.sh" "$dest/codex/tools/"
}

# Repository-local identity only: the host may have no global git user, and a
# global commit.gpgsign would otherwise break these commits.
init_repo() {
  local dir="$1"
  git -C "$dir" init -q
  git -C "$dir" symbolic-ref HEAD refs/heads/main
  git -C "$dir" config user.name 'aisoft test'
  git -C "$dir" config user.email 'aisoft-test@example.invalid'
  git -C "$dir" config commit.gpgsign false
  git -C "$dir" add -A
  git -C "$dir" commit -q -m 'base'
}

attach_remote() {
  local dir="$1" remote="$2"
  git init -q --bare "$remote"
  git -C "$dir" remote add origin "$remote"
  git -C "$dir" push -q -u origin main
}

run_installer() {
  local checkout="$1" install_root="$2"
  AISOFT_HOST_ACCESS_INSTALL_ROOT="$install_root" \
    bash "$checkout/codex/install-host-access-broker.sh" 2>&1
}

assert_provenance() {
  local output="$1" label="$2"
  grep -Fq 'source checkout:' <<<"$output" ||
    fail "$label: missing source checkout line"
  grep -Eq '^source commit:     [0-9a-f]+ \(' <<<"$output" ||
    fail "$label: missing or unreadable source commit line"
  grep -Fq "source operations: $expected_operations" <<<"$output" ||
    fail "$label: source operations line does not report $expected_operations"
}

assert_installed() {
  local install_root="$1" label="$2"
  [[ -f "$install_root/usr/local/share/aisoft/host-access-broker.json" ]] ||
    fail "$label: manifest was not installed"
  [[ -x "$install_root/usr/local/libexec/aisoft/host-access-broker" ]] ||
    fail "$label: broker entrypoint was not installed"
  [[ -x "$install_root/usr/local/libexec/aisoft/bootstrap-gitea-service-account" ]] ||
    fail "$label: bootstrap tool was not installed"
  [[ ! -e "$install_root/usr/local/libexec/aisoft/rollback-gitea-routine-pilot" ]] ||
    fail "$label: retired rollback tool was installed"
  cmp -s "$ROOT/codex/tools/bootstrap-gitea-service-account.sh" \
    "$install_root/usr/local/libexec/aisoft/bootstrap-gitea-service-account" ||
    fail "$label: bootstrap tool bytes differ"
}

# --- level with upstream: installs, and prints what it installed -------------
level="$TMP/level"
make_source_tree "$level"
init_repo "$level"
attach_remote "$level" "$TMP/level-remote.git"

if ! level_out="$(run_installer "$level" "$TMP/root-level")"; then
  fail "level checkout install failed: $level_out"
fi
assert_provenance "$level_out" 'level'
grep -Fq 'level with origin/main' <<<"$level_out" ||
  fail 'level: sync state should report being level with origin/main'
grep -Fq 'installed host-access-broker/v1 candidate' <<<"$level_out" ||
  fail 'level: installer did not report an install'
assert_installed "$TMP/root-level" 'level'

# The no-op path is the one misread in #162, so provenance has to survive it.
if ! repeat_out="$(run_installer "$level" "$TMP/root-level")"; then
  fail "level checkout re-install failed: $repeat_out"
fi
assert_provenance "$repeat_out" 'no-op'
grep -Fq 'already current (no-op)' <<<"$repeat_out" ||
  fail 'no-op: second install should be a no-op'

# --- behind upstream: refuses, before writing anything -----------------------
behind="$TMP/behind"
make_source_tree "$behind"
init_repo "$behind"
attach_remote "$behind" "$TMP/behind-remote.git"
git -C "$behind" commit -q --allow-empty -m 'merged upstream commit'
git -C "$behind" push -q origin main
git -C "$behind" reset -q --hard HEAD~1

if behind_out="$(run_installer "$behind" "$TMP/root-behind")"; then
  fail "behind checkout must not install: $behind_out"
fi
grep -Fq '1 commit(s) behind origin/main' <<<"$behind_out" ||
  fail 'behind: refusal must state how far behind the checkout is'
grep -Fq 'merge --ff-only origin/main' <<<"$behind_out" ||
  fail 'behind: refusal must name the fast-forward remedy'
assert_provenance "$behind_out" 'behind'
[[ ! -e "$TMP/root-behind" ]] ||
  fail 'behind: refusal must happen before any filesystem write'

# --- no remote: warns, then installs ----------------------------------------
solo="$TMP/no-remote"
make_source_tree "$solo"
init_repo "$solo"

if ! solo_out="$(run_installer "$solo" "$TMP/root-no-remote")"; then
  fail "no-remote checkout install failed: $solo_out"
fi
grep -Fq 'has no upstream' <<<"$solo_out" ||
  fail 'no-remote: expected an unchecked-staleness warning'
grep -Fq 'WARNING: install-host-access-broker:' <<<"$solo_out" ||
  fail 'no-remote: warning must be labelled'
assert_provenance "$solo_out" 'no-remote'
assert_installed "$TMP/root-no-remote" 'no-remote'

# --- detached HEAD: warns, then installs ------------------------------------
detached="$TMP/detached"
make_source_tree "$detached"
init_repo "$detached"
attach_remote "$detached" "$TMP/detached-remote.git"
git -C "$detached" checkout -q --detach

if ! detached_out="$(run_installer "$detached" "$TMP/root-detached")"; then
  fail "detached checkout install failed: $detached_out"
fi
grep -Fq 'detached HEAD' <<<"$detached_out" ||
  fail 'detached: expected a detached-HEAD warning'
assert_installed "$TMP/root-detached" 'detached'

# --- not a git checkout: warns, then installs -------------------------------
plain="$TMP/plain"
make_source_tree "$plain"

# The temp checkout has no repository of its own; the ceiling stops git from
# discovering some unrelated repository above it and reporting a commit.
if ! plain_out="$(export GIT_CEILING_DIRECTORIES="$TMP"; run_installer "$plain" "$TMP/root-plain")"; then
  fail "non-git checkout install failed: $plain_out"
fi
grep -Fq 'not a git checkout' <<<"$plain_out" ||
  fail 'non-git: expected a not-a-git-checkout warning'
grep -Fq "source operations: $expected_operations" <<<"$plain_out" ||
  fail 'non-git: operations count must still be reported'
assert_installed "$TMP/root-plain" 'non-git'

# --- #483: git.push.change.expected across versions and broken installs ------
# The previous version is the real one, exported from the commit #483 started
# from. Both trees carry the synthetic manifests, and every request names their
# one project without a Mac checkout: a broker that knows the operation stops
# there with TARGET_UNAVAILABLE, before any credential, Git or network use.
PREVIOUS_COMMIT=13d9fc890319c67758f1c6ff3f6e630550852218
export PYTHONDONTWRITEBYTECODE=1
# These trees are not checkouts; keep git from finding a repository above them.
install_fixture() { GIT_CEILING_DIRECTORIES="$TMP" run_installer "$@"; }
mkdir -p "$TMP/previous-export"
git -C "$ROOT" cat-file -e "$PREVIOUS_COMMIT^{commit}" 2>/dev/null ||
  fail "commit $PREVIOUS_COMMIT is not in this checkout: these samples install the previous version from history and need a full clone (git fetch --unshallow)"
git -C "$ROOT" archive "$PREVIOUS_COMMIT" codex | tar -x -C "$TMP/previous-export"
make_source_tree "$TMP/previous" "$TMP/previous-export"
make_source_tree "$TMP/current"
for name in host-access-broker gitea-governance; do
  cp "$TMP/previous-export/codex/tests/fixtures/manifests/$name.json" "$TMP/previous/codex/config/"
  cp "$ROOT/codex/tests/fixtures/manifests/$name.json" "$TMP/current/codex/config/"
done

# The installed wrapper names /usr/local, so run a copy that names this root.
installed_broker() {
  local root="$1"
  shift
  sed "s#/usr/local/#$root/usr/local/#g" \
    "$root/usr/local/libexec/aisoft/host-access-broker" >"$root/broker-under-test"
  (cd "$TMP" && bash "$root/broker-under-test" --project myapp "$@")
}

# Prints "<code> <has push facts>" for the one refusal every request ends in.
request() {
  local root="$1" output
  shift
  if output="$(installed_broker "$root" "$@" 2>&1)"; then
    fail "request unexpectedly succeeded: $output"
  fi
  jq -r '"\(.code) \(has("push"))"' <<<"$output" || fail "refusal is not one JSON object: $output"
}
request_new() {
  request "$1" --operation git.push.change.expected --branch change/70-broker-fixture \
    --sha "$(printf 'b%.0s' {1..40})"
}
request_old() { request "$1" --operation git.push.change --branch change/70-broker-fixture; }

expect() {
  [[ "$2" == "$3" ]] || fail "$1: expected '$3', got '$2'"
}

assert_matches_source() {
  local root="$1" tree="$2" file
  for file in "$tree"/codex/runtime/aisoft_host_access/*.py; do
    cmp -s "$file" "$root/usr/local/lib/aisoft-host-access/aisoft_host_access/${file##*/}" ||
      fail "$3: ${file##*/} differs from the source"
  done
  cmp -s "$tree/codex/runtime/aisoft_main_integration.py" \
    "$root/usr/local/lib/aisoft-host-access/aisoft_main_integration.py" ||
    fail "$3: aisoft_main_integration.py differs from the source"
  cmp -s "$tree/codex/config/host-access-broker.json" \
    "$root/usr/local/share/aisoft/host-access-broker.json" ||
    fail "$3: manifest differs from the source"
}

new_available='TARGET_UNAVAILABLE true'
old_available='TARGET_UNAVAILABLE false'
new_unknown='REQUEST_DENIED false'

# S23: the installed previous version refuses the new operation by name. The old
# operation would have ended in TARGET_UNAVAILABLE, so it was not run instead.
upgrade="$TMP/root-upgrade"
install_fixture "$TMP/previous" "$upgrade" >/dev/null || fail 'previous version did not install'
expect 'S23 new operation' "$(request_new "$upgrade")" "$new_unknown"
expect 'S23 old operation' "$(request_old "$upgrade")" "$old_available"

# The code under test is the one in the temporary root, not a real installation.
loaded="$(PYTHONVERBOSE=1 installed_broker "$upgrade" --operation git.push.change \
  --branch change/70-broker-fixture 2>&1 || true)"
loaded="$(grep -E 'code object from .*aisoft' <<<"$loaded")" || fail 'no loaded broker module was reported'
grep -Fq "$upgrade/usr/local/lib/aisoft-host-access/aisoft_host_access/contract.py" <<<"$loaded" ||
  fail 'the temporary runtime was not loaded'
[[ -z "$(grep -vF "$upgrade/usr/local/lib/aisoft-host-access/" <<<"$loaded" || true)" ]] ||
  fail "a broker module was loaded from elsewhere: $loaded"

# S22: the previous runtime with the new manifest refuses everything. The other
# direction is the first interruption below.
mixed="$TMP/root-mixed"
install_fixture "$TMP/previous" "$mixed" >/dev/null || fail 'previous version did not install for S22'
cp "$TMP/current/codex/config/host-access-broker.json" "$mixed/usr/local/share/aisoft/"
expect 'S22 new operation' "$(request_new "$mixed")" 'CONTRACT_INVALID false'
expect 'S22 old operation' "$(request_old "$mixed")" 'CONTRACT_INVALID false'

# S24: stop the installer right before, or right after, it replaces the manifest.
real_install="$(command -v install)"
mkdir -p "$TMP/shim"
cat >"$TMP/shim/install" <<SHIM
#!/usr/bin/env bash
if [[ "\${!#}" == */share/aisoft/host-access-broker.json ]]; then
  [[ "\$STOP" == before ]] || "$real_install" "\$@"
  exit 9
fi
exec "$real_install" "\$@"
SHIM
chmod +x "$TMP/shim/install"
for STOP in before after; do
  export STOP
  root="$TMP/root-stopped-$STOP"
  install_fixture "$TMP/previous" "$root" >/dev/null || fail "S24 $STOP: previous version did not install"
  if stopped="$(PATH="$TMP/shim:$PATH" install_fixture "$TMP/current" "$root")"; then
    fail "S24 $STOP: the interrupted installer reported success"
  fi
  if grep -Fq 'host-access-broker/v1 candidate' <<<"$stopped"; then
    fail "S24 $STOP: an interrupted install must not read as finished"
  fi
  new="$(request_new "$root")" old="$(request_old "$root")"
  if [[ "$STOP" == before ]]; then
    expect 'S24 before: new operation' "$new" 'CONTRACT_INVALID true'
    expect 'S24 before: old operation' "$old" 'CONTRACT_INVALID false'
  else
    [[ "$new" == "$new_available" || "$new" == CONTRACT_INVALID* || "$new" == "$new_unknown" ]] ||
      fail "S24 after: unexpected new operation result: $new"
    [[ "$old" == "$old_available" || "$old" == CONTRACT_INVALID* ]] ||
      fail "S24 after: unexpected old operation result: $old"
  fi
  install_fixture "$TMP/current" "$root" >/dev/null || fail "S24 $STOP: the rerun failed"
  assert_matches_source "$root" "$TMP/current" "S24 $STOP"
  expect "S24 $STOP: new operation after the rerun" "$(request_new "$root")" "$new_available"
  expect "S24 $STOP: old operation after the rerun" "$(request_old "$root")" "$old_available"
done

# Review round 1, B5: stop before each file the upgrade writes, in the order the
# installer writes them. Whatever mixture that leaves, both operations must end
# in a result or in one JSON refusal. A real push against a local bare remote
# also covers the calls between the files, which a refusal alone never reaches.
cat >"$TMP/shim-count" <<SHIM
#!/usr/bin/env bash
target="\${!#}"
if [[ "\$1" != -d && "\$target" != *.previous ]]; then
  printf '%s\n' "\${target##*/}" >>"\$COUNT_FILE"
  [[ "\$(wc -l <"\$COUNT_FILE")" -le "\$ALLOWED" ]] || exit 9
fi
exec "$real_install" "\$@"
SHIM
mkdir -p "$TMP/shim-each"
mv "$TMP/shim-count" "$TMP/shim-each/install"
chmod +x "$TMP/shim-each/install"

cat >"$TMP/mixed-push.py" <<'PY'
"""Run requests from throwaway repositories with exactly the files installed in argv[1].

Usage: mixed-push.py ROOT SOURCE site|project REQUEST... ; prints one code per request.
"repeated" is the new operation with --sha given twice, the right value last.
"new-then-old" and "old-then-new" name both operations, with the arguments the
one named last accepts.
"""
import contextlib, dataclasses, io, json, os, sys, tempfile
from pathlib import Path
from unittest.mock import patch

root, source, entry = Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[3]
library = root / "usr/local/lib/aisoft-host-access"
sys.path[:0] = [str(library), source + "/codex/runtime"]
import aisoft_host_access.broker as broker
import aisoft_host_access.contract as contract
import aisoft_main_integration as integration
if entry == "site":
    import aisoft_host_access.cli as cli
else:
    import aisoft_host_access.project_cli as cli
    import aisoft_host_access.project_source as project_source
from tests.project_source_fixture import (
    AGENT, BRANCH, SENTINEL, SESSION, FakeGitea, build_project, git, remote_runner)
for module in (cli, broker, contract, integration):
    assert Path(module.__file__).is_relative_to(library), module.__file__
os.environ["AISOFT_SESSION_ID"] = SESSION
share = root / "usr/local/share/aisoft"


@contextlib.contextmanager
def site(remote, canonical, linked):
    load, real = cli.load_access_contract, broker.HostAccessBroker

    class Credentials:
        def resolve(self, project, _operation):
            return broker.ResolvedCredential(project.project_agent, "fake-token")

    def local_contract(*paths):
        value = load(*paths)
        return dataclasses.replace(value, projects=tuple(
            dataclasses.replace(item, mac_checkout=str(canonical))
            if item.project_id == "aisoft-platform" else item for item in value.projects))

    def local_broker(value, **options):
        return real(value, credentials=Credentials(), runner=remote_runner(remote, []),
                    transport=lambda *_args, **_options: (
                        200, {}, b'{"login":"aisoft-platform-agent","is_admin":false}'),
                    invocation_cwd=str(linked), **options)
    with patch.object(cli, "load_access_contract", local_contract), \
            patch.object(cli, "HostAccessBroker", local_broker):
        yield ["--access-manifest", str(share / "host-access-broker.json"),
               "--governance-manifest", str(share / "gitea-governance.json"),
               "broker", "--project", "aisoft-platform"]


@contextlib.contextmanager
def project(remote, _canonical, linked):
    real = project_source.ProjectSourceBroker

    def local_broker(declared, **options):
        credentials = project_source.ProjectCredentials(declared, fill=lambda _declared: (AGENT, SENTINEL))
        return real(declared, credentials=credentials, transport=FakeGitea(),
                    runner=remote_runner(remote, []), **options)
    with patch.object(cli, "ProjectSourceBroker", local_broker):
        yield []


def run(request):
    with tempfile.TemporaryDirectory() as temporary:
        options = {} if entry == "project" else {
            "remote_url": "http://gitea-ci.orb.local:3000/admin/aisoft-platform.git"}
        remote, canonical, linked = build_project(temporary, **options)
        head = git(["rev-parse", "HEAD"], cwd=linked)
        old, new = ["--operation", "git.push.change"], ["--operation", "git.push.change.expected"]
        argv = {"old": old, "new": new, "repeated": [*new, "--sha", "c" * 40],
                "new-then-old": [*new, *old], "old-then-new": [*old, *new]}[request] + ["--branch", BRANCH]
        if request not in {"old", "new-then-old"}:
            argv += ["--sha", head]
        stdout, stderr = io.StringIO(), io.StringIO()
        previous = os.getcwd()
        os.chdir(linked)
        try:
            with (site if entry == "site" else project)(remote, canonical, linked) as prefix, \
                    contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                code = cli.main([*prefix, *argv])
        finally:
            os.chdir(previous)
        value = json.loads(stdout.getvalue() if code == 0 else stderr.getvalue())
        published = git(["for-each-ref", "--format=%(objectname)", "refs/heads/" + BRANCH], cwd=remote)
        assert published == (head if code == 0 else ""), (request, code, published)
        return value["code"]


for item in sys.argv[4:]:
    print(run(item))
PY

mixed_push() {
  python3 "$TMP/mixed-push.py" "$1" "$ROOT" site "$2" 2>&1 ||
    fail "B5 after $3 file(s): the $2 push ended in an unhandled error"
}

seed="$TMP/root-seed"
install_fixture "$TMP/previous" "$seed" >/dev/null || fail 'B5: previous version did not install'
export COUNT_FILE="$TMP/installed-files" ALLOWED
for ((ALLOWED = 0; ALLOWED < 40; ALLOWED++)); do
  root="$TMP/root-each-$ALLOWED"
  cp -R "$seed" "$root"
  : >"$COUNT_FILE"
  finished=0
  PATH="$TMP/shim-each:$PATH" install_fixture "$TMP/current" "$root" >/dev/null && finished=1
  for operation in old new; do
    result="$("request_$operation" "$root")" || fail "B5 after $ALLOWED file(s): $result"
    case "$result" in
      "$old_available" | "$new_available" | 'CONTRACT_INVALID '* | 'REQUEST_DENIED '*) ;;
      # An older command line reaches the new broker without the strict check.
      'ARGUMENT_MISMATCH '*) [[ "$operation" == new ]] || fail "B5 after $ALLOWED file(s): $result" ;;
      *) fail "B5 after $ALLOWED file(s): unexpected $operation result: $result" ;;
    esac
  done
  old="$(mixed_push "$root" old "$ALLOWED")" || fail "$old"
  new="$(mixed_push "$root" new "$ALLOWED")" || fail "$new"
  [[ "$old" == PUBLISHED || "$old" == CONTRACT_INVALID ]] ||
    fail "B5 after $ALLOWED file(s): unexpected old push result: $old"
  if [[ "$finished" == 1 ]]; then
    expect 'B5 finished: old push' "$old" PUBLISHED
    expect 'B5 finished: new push' "$new" PUBLISHED
    break
  fi
  printf 'B5 stopped before %s: old %s, new %s\n' "$(tail -n 1 "$COUNT_FILE")" "$old" "$new"
done
[[ "$finished" == 1 && "$ALLOWED" -ge 7 ]] || fail "B5: the installer was not stopped between its files"

# Review round 2, B5: any mixture of the two versions, not only the ones the
# installer's order can leave. The site entry runs every combination of the
# files it loads; the project entry runs one file old and one file new for each.
# The new operation writes only when every file is new, a repeated --sha never
# writes, and the old operation works or is refused as a whole. Naming both
# operations never writes either, with one known exception: while the command
# line file itself is still the old one, it keeps the last name as it always
# did, so "new then old" is an ordinary old push (#483, open risk).
cat >"$TMP/matrix.py" <<'PY'
import itertools, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

driver, previous, current, source, work = map(Path, sys.argv[1:])
package = "usr/local/lib/aisoft-host-access/aisoft_host_access/"
shared = [package + "broker.py", package + "cli.py", package + "contract.py",
          "usr/local/lib/aisoft-host-access/aisoft_main_integration.py"]
files = {"site": [*shared, "usr/local/share/aisoft/host-access-broker.json"],
         "project": [*shared, package + "project_cli.py", package + "project_source.py"]}
cases = [("site", mask) for mask in itertools.product((0, 1), repeat=5)]
for index in range(6):
    alone = tuple(int(item == index) for item in range(6))
    cases += [("project", alone), ("project", tuple(1 - item for item in alone))]
cases.append(("project", (1,) * 6))


def run(case):
    entry, mask = case
    root = work / (entry + "".join(map(str, mask)))
    shutil.copytree(previous, root)
    for name, new in zip(files[entry], mask):
        if new:
            shutil.copy(current / name, root / name)
    result = subprocess.run([sys.executable, str(driver), str(root), str(source), entry,
                             "old", "new", "repeated", "new-then-old", "old-then-new"],
                            capture_output=True, text=True, check=False)
    shutil.rmtree(root)
    if result.returncode != 0:
        return [entry, mask, "unhandled: " + result.stderr.strip().splitlines()[-1]]
    old, new, *refused = codes = result.stdout.split()
    command_line = package + ("cli.py" if entry == "site" else "project_cli.py")
    if not mask[files[entry].index(command_line)]:
        # The known exception: exactly what the old operation alone does here.
        if refused.pop(1) != old:
            return [entry, mask, *codes]
    good = (old in {"PUBLISHED", "CONTRACT_INVALID"} and (new == "PUBLISHED") == all(mask)
            and new != "NOOP" and not {"PUBLISHED", "NOOP"} & set(refused))
    return None if good else [entry, mask, *codes]


with ThreadPoolExecutor(2) as pool:
    bad = [item for item in pool.map(run, cases) if item]
for item in bad:
    print("B5 mixture", *item, file=sys.stderr)
print(f"B5 mixtures: {len(cases)} run, {len(bad)} wrong")
sys.exit(bool(bad))
PY
mkdir -p "$TMP/matrix"
python3 "$TMP/matrix.py" "$TMP/mixed-push.py" "$seed" "$TMP/root-stopped-after" "$ROOT" "$TMP/matrix" ||
  fail 'B5: a mixture of versions is not handled'

# S25: installing the matching previous version again removes the operation.
install_fixture "$TMP/current" "$upgrade" >/dev/null || fail 'S25: the upgrade failed'
expect 'S25 upgraded' "$(request_new "$upgrade")" "$new_available"
install_fixture "$TMP/previous" "$upgrade" >/dev/null || fail 'S25: the rollback failed'
assert_matches_source "$upgrade" "$TMP/previous" 'S25'
expect 'S25 new operation' "$(request_new "$upgrade")" "$new_unknown"
expect 'S25 old operation' "$(request_old "$upgrade")" "$old_available"

printf '%s\n' 'host-access-broker installer tests passed'
