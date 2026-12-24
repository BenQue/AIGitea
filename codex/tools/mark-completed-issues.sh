#!/usr/bin/env bash
# Advance merged Issues that need no deployment to the completed terminal state
# (#115).
#
# This is the merged-phase executor. Nothing else is in a position to be one:
# the controller's lifecycle writes all live inside the Loop, and the Loop ends
# when it opens the pull request; mark-deployed-issues.sh only covers changes
# that actually ship. So an Issue whose contract requires no deployment had no
# component able to observe its merge and move it off pr-open.
#
# Posture differs from mark-deployed-issues.sh on purpose. That one is a
# deployment hook and must never fail an already successful deployment, so every
# missing prerequisite is a warning and exit 0. This one is run deliberately by
# an operator: a prerequisite it cannot satisfy is an error, because silently
# doing nothing would read as "every Issue was already correct".
#
# The judgement lives here, never in the broker: which Issues are candidates,
# whether each one's contract required a verification document, and whether that
# repository's deployment chain is guaranteed to cover the merge and write
# deployed instead (#192). The broker performs one constrained write and knows
# nothing about change documents or the governance manifest.
set -euo pipefail
set +x

fail() {
  printf 'ERROR: mark-completed: %s\n' "$*" >&2
  exit 1
}

tool_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
repo=""
range=""
# No default (#184). This tool writes a terminal lifecycle label, so a project id
# that is never checked against --repo does not merely misreport: it stamps one
# repository's finishing verdict onto another repository's same-numbered Issue.
project=""
apply=0
issues=()

while [ "$#" -gt 0 ]; do
  case "$1" in
    --repo) repo="${2:-}"; shift 2 ;;
    --range) range="${2:-}"; shift 2 ;;
    --project) project="${2:-}"; shift 2 ;;
    --apply) apply=1; shift ;;
    --) shift; break ;;
    -*) fail "unknown option: $1" ;;
    *) issues+=("$1"); shift ;;
  esac
done
issues+=("$@")

if [ -z "$repo" ]; then
  repo="$(cd -- "$tool_dir/../.." && pwd)"
fi
[ -d "$repo/docs/changes" ] || fail "no docs/changes under $repo; --repo must be a change checkout"
for binary in jq git python3; do
  command -v "$binary" >/dev/null 2>&1 || fail "$binary is required"
done

# Same-directory first, matching the flat install layout the other tools use.
if [ -x "$tool_dir/host-access-broker.sh" ]; then
  broker="$tool_dir/host-access-broker.sh"
elif [ -x /usr/local/libexec/aisoft/host-access-broker ]; then
  broker=/usr/local/libexec/aisoft/host-access-broker
else
  broker=""
fi

# Shared merge-range resolution (#175), same same-directory-first convention.
# It is not optional: without it a --range run has no way to report which
# commits it covered, and reporting that is the whole reason the range is
# resolved up front rather than piped straight into the Issue list.
if [ -f "$tool_dir/change-merge-range.sh" ]; then
  # shellcheck disable=SC1090,SC1091
  . "$tool_dir/change-merge-range.sh"
elif [ -f "$tool_dir/../agent/change-merge-range.sh" ]; then
  # shellcheck disable=SC1090,SC1091
  . "$tool_dir/../agent/change-merge-range.sh"
else
  fail 'shared merge range library change-merge-range.sh is unavailable'
fi

# The runtime supplies resolve-documents. Repository layout first; otherwise
# whatever PYTHONPATH the install already exports, as the VM agents do.
if [ -d "$tool_dir/../runtime" ]; then
  PYTHONPATH="$(cd -- "$tool_dir/../runtime" && pwd)${PYTHONPATH:+:$PYTHONPATH}"
  export PYTHONPATH
fi

# --project names one thing and one thing only: a project id in the host access
# manifest. It used to name two, which is what #172 fixed. The broker takes the
# project id; the governance manifest is keyed by repository name; and those two
# coincide for only four of the ten projects, so on the other six every run died
# in the lookup below before it reached a single Issue.
#
# The repository is therefore derived, never passed. The host access manifest
# already declares the mapping and aisoft_host_access.contract already enforces
# that it is a bijection whose values all exist in the governance manifest
# (duplicate project_id / duplicate repository mapping / repository is absent
# from governance). Reading that declaration costs one lookup; asking the caller
# for the repository as well would re-derive a guarantee that exists, and hand
# the caller a second name to get wrong.
#
# #184 removes the other half of the same problem: which project id. It is now
# derived from the checkout's own Git remote, and --project is an override that
# must agree rather than a default nothing checks. Both derivations live in the
# shared library, sourced with the same same-directory-first convention as the
# merge range one above.
if [ -f "$tool_dir/aisoft-project-target.sh" ]; then
  # shellcheck disable=SC1090,SC1091
  . "$tool_dir/aisoft-project-target.sh"
elif [ -f "$tool_dir/../agent/aisoft-project-target.sh" ]; then
  # shellcheck disable=SC1090,SC1091
  . "$tool_dir/../agent/aisoft-project-target.sh"
else
  fail 'shared project target library aisoft-project-target.sh is unavailable'
fi
aisoft_resolve_project_target "$tool_dir" "$repo" "$project" ||
  fail "$AISOFT_PROJECT_TARGET_ERROR"
project="$AISOFT_PROJECT_ID"
repository="$AISOFT_PROJECT_REPOSITORY"

# Whether a project has an application deployment chain that writes deployed is a
# property of the repository, not of any single change, so it is declared once in
# the governance manifest (#163), keyed by repository name — hence the lookup
# above. AISOFT_GOVERNANCE_MANIFEST is the variable aisoft_loop/change_control.py
# already defines for this file, so there is one name for "where the manifest is".
manifest="${AISOFT_GOVERNANCE_MANIFEST:-}"
if [ -z "$manifest" ]; then
  if [ -f "$tool_dir/../config/gitea-governance.json" ]; then
    manifest="$(cd -- "$tool_dir/../config" && pwd)/gitea-governance.json"
  else
    manifest=/usr/local/share/aisoft/gitea-governance.json
  fi
fi

# Read once, up front. A manifest this tool cannot read leaves it unable to tell
# whether deployed is reachable at all, and skipping silently in that state is
# precisely the bug #163 exists to fix, so it is an error — the same posture the
# header states for every other prerequisite. A manifest that simply does not
# declare the key is not an error: absence is a fourth answer handled with the
# three declared ones below.
declared_lifecycle=""
if [ "$AISOFT_ACCESS_SOURCE" = project ]; then
  # A project-declared checkout carries the declaration itself (#434).
  manifest="$repo/.aisoft/project.json"
  if ! declared_lifecycle="$(jq -er '.deployment_lifecycle' "$manifest" 2>&1)"; then
    fail "cannot read deployment_lifecycle from $manifest: $declared_lifecycle"
  fi
else
[ -f "$manifest" ] || fail "governance manifest not found: $manifest"
if ! declared_lifecycle="$(
  jq -er --arg name "$repository" '
    [.repositories[] | select(.name == $name)] as $entries
    | if ($entries | length) == 1
      then ($entries[0].deployment_lifecycle // "")
      else error("not exactly one manifest repository named " + $name)
      end
  ' "$manifest" 2>&1
)"; then
  fail "cannot read deployment_lifecycle for repository $repository (project $project) from $manifest: $declared_lifecycle"
fi
fi

# What the declaration answers is not "does this repository deploy" but "will its
# deployment chain cover this merge" (#192). Only the first of those makes waiting
# for deployed correct: a wait that has no guaranteed end is how an Issue reaches
# no terminal state at all, which is the failure #163 exists to fix.
#
# The undeclared case is the fourth answer and it shares the selective branch,
# matched here rather than assigned into a variable: the default's name belongs to
# aisoft_gitea_governance.contract, and a second copy of it in a second language is
# exactly the drift that copy rule exists to prevent.
#
# An unrecognised value is an error, not a branch. This tool writes a terminal
# label off this declaration; falling into either branch on a value it does not
# understand would make a typo read as a decision.
case "$declared_lifecycle" in
  application-deploy) lifecycle_branch=every-merge ;;
  application-deploy-selective | '') lifecycle_branch=selective ;;
  none) lifecycle_branch=no-chain ;;
  *) fail "unsupported deployment_lifecycle for repository $repository (project $project) in $manifest: $declared_lifecycle" ;;
esac

# A range is resolved once, up front, and what it resolved to is reported before
# anything else happens (#175). origin/main~N is evaluated when this process
# starts, not when the operator fetched and not when the operator approved a
# plan, so a range anchored on it can silently cover somebody else's merge. The
# selector line names every commit the range actually covered and hands back
# `pinned` -- the Issue numbers, which no ref movement can change -- for the
# --apply rerun. Not called inside "$(...)": the fork would discard the result.
if [ -n "$range" ]; then
  aisoft_merge_range_resolve "$repo" "$range" ||
    fail "cannot resolve --range $range against $repo"
  printf '%s\n' "$AISOFT_MERGE_RANGE_SELECTOR"
  if [ "${#AISOFT_MERGE_RANGE_ISSUES[@]}" -gt 0 ]; then
    issues+=("${AISOFT_MERGE_RANGE_ISSUES[@]}")
  fi
fi

# A range that selected nothing is not the same failure as no selector at all,
# and saying so is the point: "you gave none" sends the operator to look for a
# missing argument, when in fact the argument was there and aimed somewhere
# empty. That is the mis-aim of #175 in its most extreme form.
if [ "${#issues[@]}" -eq 0 ]; then
  if [ -n "$range" ]; then
    if [ "$AISOFT_MERGE_RANGE_COMMIT_COUNT" -eq 0 ]; then
      fail "--range $range covers no commits in $repo; see the selector line above. A range anchored on a moving ref such as origin/main~N resolves when this command runs, not when you fetched."
    fi
    fail "--range $range covers $AISOFT_MERGE_RANGE_COMMIT_COUNT commit(s), none of which names an Issue; see the selector line above for what it covered."
  fi
  fail 'no Issue selector given; pass Issue numbers or --range <git range>'
fi

# issue_commit is set by the loop below and read here rather than passed: every
# line of one iteration reports the same commit, and threading it through eight
# call sites would say nothing the loop variable does not.
issue_commit=""
# project and repository are read from the resolver, not passed in: "which
# repository is this line about" is precisely the question #184 answered wrongly
# and silently, and a field a call site could forget to fill would be no answer.
emit() {
  jq -cn --argjson issue "$1" --arg action "$2" --arg reason "$3" \
    --arg detail "$4" --argjson applied "$5" --arg result "$6" \
    --arg commit "$issue_commit" \
    --arg project "$project" --arg repository "$repository" '
    {issue: $issue, project: $project, repository: $repository,
     action: $action, applied: $applied}
    + (if $commit == "" then {} else {commit: $commit} end)
    + (if $reason == "" then {} else {reason: $reason} end)
    + (if $detail == "" then {} else {detail: $detail} end)
    + (if $result == "" then {} else {result: $result} end)
  '
}

# #478: the check of independent acceptance. It decides whether a terminal label is
# written for an enabled project, so nothing of this shell reaches it: its environment is
# fixed and its Python takes no module from the caller or the current directory. A flat
# layout has no runtime beside it; one that the caller's PYTHONPATH names can say that
# something is missing, but its "complete" is not taken. That nothing is enabled is taken
# only where nothing can be: on a host without a site configuration.
acceptance_path=/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin
acceptance_site=/usr/local/etc/aisoft/acceptance
acceptance_runtime=""
acceptance_runtime_given=1
if [ -d "$tool_dir/../runtime" ]; then
  acceptance_runtime="$(cd -- "$tool_dir/../runtime" && pwd)"
  acceptance_runtime_given=0
else
  IFS=: read -r -a runtime_entries <<<"${PYTHONPATH:-}"
  for runtime_entry in ${runtime_entries[@]+"${runtime_entries[@]}"}; do
    if [ -n "$runtime_entry" ] && [ -f "$runtime_entry/aisoft_loop/cli.py" ]; then
      acceptance_runtime="$(cd -- "$runtime_entry" && pwd)"
      break
    fi
  done
fi
acceptance_check() {
  env -i LANG=C.UTF-8 LC_ALL=C.UTF-8 PATH="$acceptance_path" python3 -I -B -c '
import sys
runtime = sys.argv.pop(1)
if runtime:
    sys.path.insert(0, runtime)
from aisoft_loop.cli import main
raise SystemExit(main())' "$acceptance_runtime" acceptance-complete "$@"
}

# Only a directory that is clearly not there counts as none; one that cannot be looked at
# is there, the same as for the check.
acceptance_site_absent() {
  env -i PATH="$acceptance_path" python3 -I -B -c '
import os, sys
try:
    os.lstat(sys.argv[1])
except FileNotFoundError:
    raise SystemExit(0)
raise SystemExit(1)' "$acceptance_site" 2>/dev/null
}

# One typed call through the source the check has read from (its answer is in $gate),
# started the way the check started it: the site entry from /, the entry of a project
# that declares itself from its checkout.
acceptance_invoke() (
  entry="$(jq -er '.target.entry' <<<"$gate")" || exit 1
  account_home="$(env -i PATH="$acceptance_path" python3 -I -c \
    'import os, pwd; print(pwd.getpwuid(os.geteuid()).pw_dir)')" || exit 1
  if [ "$(jq -r '.target.source' <<<"$gate")" = project ]; then
    cd -- "$repo" || exit 1
  else
    set -- --project "$(jq -r '.target.project' <<<"$gate")" "$@"
    cd / || exit 1
  fi
  env -i HOME="$account_home" LANG=C.UTF-8 LC_ALL=C.UTF-8 PATH="$acceptance_path" PYTHONDONTWRITEBYTECODE=1 \
    "$entry" "$@"
)

# The address of the repository a label of this run would land in. The check compares it
# with the repository it judges: a name can belong to several. An address that carries a
# user is not passed on, and then no enabled project is written. What the entry is really
# told is the project, so the check gets that too. The entry of a project that declares
# itself is told none; it goes by the owner/name in the declaration.
writes_to=""
writes_project="$project"
if [ "$AISOFT_ACCESS_SOURCE" = project ]; then
  declared_target="$(aisoft_project_declared_repository "$repo" || true)"
  declared_target="${declared_target#*$'\t'}"
  writes_project="${declared_target#*$'\t'}"
  writes_to="$(git -C "$repo" remote get-url "${declared_target%%$'\t'*}" 2>/dev/null || true)"
elif prefix="$(jq -er '"\(.base_url)/\(.owner)"' "$manifest" 2>/dev/null)"; then
  writes_to="$prefix/$repository"
fi
case "$writes_to" in *@*) writes_to="" ;; esac

seen=""
failed=0
for issue in "${issues[@]}"; do
  case "$issue" in
    [1-9]*[!0-9]* | *[!0-9]* | '') fail "not an Issue number: $issue" ;;
  esac
  case " $seen " in *" $issue "*) continue ;; esac
  seen="$seen $issue"
  # Empty for an Issue passed as a bare number: it was not derived from any
  # commit, so there is no commit to name.
  issue_commit="$(aisoft_merge_range_commit_for "$issue" || true)"

  document_contract=""
  if ! document_contract="$(
    python3 -m aisoft_loop.cli resolve-required-documents "$issue" --repo "$repo" 2>&1
  )"; then
    emit "$issue" skip documents-unresolved \
      "invalid change documents for Issue #$issue under $repo: $document_contract" false ''
    continue
  fi
  # #289: shared strict resolver validates the declaration and actual files.
  # Read only its normalized JSON, never find/awk the summary a second time.
  # A malformed receipt cannot become a terminal write or an empty requirement.
  if ! required_docs="$(jq -er '
    .required_docs as $roles | .documents as $mapping |
    select(($roles | type) == "array" and ($roles | length) > 0
      and $roles[0] == "summary" and ($mapping | type) == "object"
      and ($roles | all(.[]; type == "string"))
      and ($roles | unique | length) == ($roles | length)
      and all($roles[]; ($mapping[.] | type) == "string")) |
    $roles[]
  ' <<<"$document_contract" 2>/dev/null)"; then
    emit "$issue" skip documents-unresolved \
      "shared resolver returned invalid required document JSON for Issue #$issue" false ''
    continue
  fi
  # #478: an Issue that uses independent acceptance reaches completed only through
  # the check after its merge, and waits for no deployment. Everything that is
  # clearly not enabled goes on exactly as before; what cannot be proven either way
  # is skipped with a reason. The answer is exactly one object that says one of three
  # things; a second one, or one that contradicts itself, is no answer.
  gate=""
  if ! gate="$(
    acceptance_check "$issue" --repo "$repo" --tools "$tool_dir" --writes-to "$writes_to" \
      --writes-project "$writes_project" 2>/dev/null
  )" || ! gate="$(jq -ces 'select(length == 1) | .[0] | select(type == "object") | select(
      (.gate == "none" and .declared == false)
      or ((.declared | type) == "boolean" and (.reason | type) == "string"
        and (.gate == "skip" or (.gate == "complete" and (.target.entry | type) == "string"))))' \
      <<<"$gate" 2>/dev/null)"; then
    emit "$issue" skip acceptance-records-unavailable \
      "the independent acceptance check for Issue #$issue did not run, so it cannot be told whether it is enabled" \
      false ''
    continue
  fi
  gate_kind="$(jq -r '.gate' <<<"$gate")"
  if [ "$gate_kind" = complete ] && [ "$acceptance_runtime_given" -eq 1 ]; then
    emit "$issue" skip acceptance-diagnostic-only \
      "the independent acceptance check for Issue #$issue came from the caller's PYTHONPATH; run the tool from its own layout" \
      false ''
    continue
  fi
  if [ "$gate_kind" = none ] && [ "$acceptance_runtime_given" -eq 1 ] && ! acceptance_site_absent; then
    emit "$issue" skip acceptance-records-unavailable \
      "that independent acceptance is not enabled for Issue #$issue was said by the caller's PYTHONPATH, and this host has a site configuration; run the tool from its own layout" \
      false ''
    continue
  fi
  if [ "$gate_kind" = skip ]; then
    gate_detail="$(jq -r '.detail // ""' <<<"$gate")"
    # A declared Issue that a deployment already labelled is not finished work.
    if [ "$(jq -r '.declared' <<<"$gate")" = true ]; then
      labels=""
      if jq -e '.target' <<<"$gate" >/dev/null; then
        labels="$(acceptance_invoke --operation gitea.issue.labels.read --number "$issue" 2>/dev/null || true)"
      elif [ -n "$broker" ] || [ "$AISOFT_ACCESS_SOURCE" = project ]; then
        labels="$(aisoft_access_invoke "$broker" --operation gitea.issue.labels.read --number "$issue" 2>/dev/null || true)"
      fi
      if jq -e '[.. | objects | .name? // empty] | index("deployed") != null' <<<"$labels" >/dev/null 2>&1; then
        gate_detail="$gate_detail; this Issue already carries deployed without a formal acceptance, so it is not complete"
      fi
    fi
    emit "$issue" skip "$(jq -r '.reason' <<<"$gate")" "$gate_detail" false ''
    continue
  fi
  # Only these two go on to a write. Not having matched anything above is no permission.
  case "$gate_kind" in
    none | complete) ;;
    *)
      emit "$issue" skip acceptance-records-unavailable \
        "the independent acceptance check for Issue #$issue gave no usable answer" false ''
      continue
      ;;
  esac

  # Two questions, and before #163 this one condition was made to answer both.
  # "Does this change owe a verification document?" is what required_docs says.
  # "Will a deployment write deployed for this merge?" is not a property of the
  # change at all — nothing in the checkout says whether a given merge ships — so
  # it is answered once by that repository's manifest declaration. Conflating them
  # left every verification-declaring platform change with neither terminal state:
  # mark-completed skipped it and no deployment ever ran to write the other one.
  #
  # #192 is the second half of the same mistake. Skipping is only ever right when
  # the wait ends, so the branch below turns on whether the chain covers every
  # merge, not on whether the chain exists. Where it does not, completed is written
  # now: a deployment that does ship this merge overwrites it (mark-deployed-issues
  # replaces the whole lifecycle dimension), while a missing label is never revisited
  # by anything. The reverse mistake is impossible — the broker refuses to demote an
  # already deployed Issue to completed.
  completed_reason=""
  completed_detail=""
  if [ "$gate_kind" = complete ]; then
    completed_reason="$(jq -r '.reason' <<<"$gate")"
    completed_detail="$(jq -r '.detail' <<<"$gate")"
  elif grep -Fxq 'verification' <<<"$required_docs"; then
    case "$lifecycle_branch" in
      every-merge)
        emit "$issue" skip requires-deployment \
          "required_docs contains verification and $repository declares that its application deployment chain deploys every merge, so this change ships and its terminal state is deployed, not completed" \
          false ''
        continue
        ;;
      selective)
        completed_reason=deployment-not-guaranteed
        completed_detail="required_docs contains verification, but $repository's application deployment chain covers only some merges: nothing guarantees one will ever ship this Issue and write deployed, so completed is written now and a deployment that does ship it replaces completed with deployed"
        ;;
      no-chain)
        completed_reason=no-deployment-chain
        completed_detail="required_docs contains verification, but $repository declares deployment_lifecycle none: nothing writes deployed there, so completed is the only reachable terminal state"
        ;;
    esac
  fi

  if [ "$apply" -eq 0 ]; then
    emit "$issue" set-completed "$completed_reason" "$completed_detail" false ''
    continue
  fi
  # What an acceptance allows is written through the source it was read from.
  invoke=(aisoft_access_invoke "$broker")
  if [ "$gate_kind" = complete ]; then
    invoke=(acceptance_invoke)
  else
    [ -n "$broker" ] || [ "$AISOFT_ACCESS_SOURCE" = project ] ||
      fail 'host access broker is unavailable; --apply needs it to write'
  fi
  written=""
  if ! written="$(
    "${invoke[@]}" --operation gitea.issue.labels.set \
      --number "$issue" --lifecycle completed
  )"; then
    emit "$issue" set-completed broker-refused \
      "broker refused the write for Issue #$issue" false ''
    failed=1
    continue
  fi
  emit "$issue" set-completed "$completed_reason" "$completed_detail" true \
    "$(jq -r '.result // "unknown"' <<<"$written")"
done

exit "$failed"
