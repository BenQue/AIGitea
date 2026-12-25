---
name: aisoft-matt-workflow
description: Configure and run the complete Matt Pocock engineering workflow inside AISoftPlatform Gitea governance. Use during repository initialization or when dispatching triage, to-spec, to-tickets, and implement without weakening protected-main, contract, PR, CI, or deployment controls.
disable-model-invocation: true
---

# AISoftPlatform Matt workflow adapter

This skill adapts the complete vendored Matt skills to AISoftPlatform. It does not replace or edit their upstream
`SKILL.md` files.

## Repository initialization

1. Finish the repository's adoption first (ADR 0003): the exact target bound by its access source (`.aisoft/project.json`
   for a self-declared project, the manifest project for site-hardened access), protected `main`, required CI and the
   27-label manifest must all be evidenced as that source requires. The project Agent permission gate applies only to
   site-hardened access; a self-declared project records the maintainer's protection read-back in its adoption Issue.
2. Explicitly invoke `$setup-matt-pocock-skills` once. Select **Other** for the tracker and use the three files under
   `templates/docs/agents/` as the Gitea, triage and domain configuration.
3. Add the upstream skill's `## Agent skills` block only in the repository instruction file selected by that skill. If
   the current run is governed by that same file, produce a reviewable proposal and apply it in a separate authorized
   governance step.
4. Confirm `docs/agents/issue-tracker.md`, `triage-labels.md` and `domain.md` exist before the first Issue flow.

## Shared engineering principles

Consult the [shared engineering principles](../aisoft-platform/references/engineering-principles.md) for planning,
implementation and review. Read them on first use; do not reload if already read in this session and unchanged.

## Per-Issue flow

1. `$triage #N` — preserve Matt's complete verify/grill/brief flow. Mutate triage labels through the platform label
   projector; `ready-for-agent` never implies `approved`.
2. Run the platform analyzer. It validates one immutable slug and creates the exact `change/N-short-description`, `docs/changes/N-short-description/`, `issue-N-short-description` tuple plus mapped summary. Existing legacy names are discovered from evidence, never selected by a caller flag.
3. Run `$to-spec #N` for every Issue and publish to the mapped `spec` file; small and development complex without a
   high-risk flag get the short form (goal, scope and non-scope, acceptance, needed risk, `git_scope`). Production complex
   keeps lifecycle `spec-drafting` until the complete contract is validated.
4. Where the route policy's `文档义务` table requires a plan, run `$to-tickets #N` and publish the approved `Txx`
   vertical-slice dependency graph to the mapped `plan` file. Every development complex owes a plan (#444), and so does every production small (#486; an undeclared phase counts as production, and one ticket is enough); a development-phase small owes none. An approved production small whose `required_docs` never declared a plan is still implemented straight from its spec. Only a contract approved before #444 without one uses synthetic `T01`. Default mode stays inside the parent Issue.
   Apply the shared [ticket slicing principles](../aisoft-platform/references/execution-adapter.md#拆票原则) when planning the graph.
   Follow the [verification rules](../aisoft-platform/references/execution-adapter.md#验证写法与映射). In each Txx
   `验证` field, put each required command, including its arguments, in a separate pair of single backticks. Make it
   runnable as written. Describe observations and evidence in plain prose. Keep examples outside that field.
   Map every AC to its tasks and verification method. One row can list multiple AC IDs or a range for a shared method.
5. After contract validation sets `approved`, the Codex session runs `$implement #N Txx` for one frontier ticket at a time.
   Follow the shared [execution adapter](../aisoft-platform/references/execution-adapter.md): record the ticket BASE before
   implementation, test, commit only this ticket locally, pin HEAD and check omissions, then review the same fixed candidate
   on both axes. Fixes append commits and revalidate the new HEAD under the existing contract. In the development phase
   (route `process` `complex-development`, route-policy `审查节奏`), skip Matt `implement`'s `/code-review` step and both axes:
   test, pin HEAD and check omissions only; the stage review covers code review.
   A production small skips the same step and axes unless its contract names `code-review` (#486).
   At start or resume and before completion, review or handoff, [trace the ticket's evidence](../aisoft-platform/references/execution-adapter.md#按需核对验收证据).
   Use the mapped originals directly if the optional lookup is unavailable. Reuse only applicable results, check conflicts
   at the source and leave later obligations open until verified.
6. Local verification first produces the final-PR candidate handoff and enters `AWAITING_PR_CONFIRMATION`. In the
   development phase (route card `confirm: 1`, #440) there is no second confirmation: after the classification read-back
   is `projected` the session opens the PR directly with `aisoft open-pr`. Otherwise, only after
   explicit confirmation may the session fast-forward push through the broker and create the one final PR with exact
   readable head, mapped summary and one `Closes #N` line, then follow required CI. Work ends at `READY_FOR_REVIEW`;
   a human merges. Deployment is independent. (The VM Development Loop and routine merge left main in #391.)

## Stable adapter interfaces

- Label projection: platform and Matt dimensions update independently while preserving unmanaged labels.
- Document resolution: use `aisoft resolve-documents N`; never guess with a broad
  glob.
- Spec publication: update only the mapped `spec` document and link it from the existing Issue.
- Plan publication: update only the mapped `plan` document with `Txx`, `blocked_by`, AC and verification mappings.
- Ticket execution: include the exact Issue and ticket in the explicit `$implement` prompt; include spec/plan paths
  only when the route requires them.
- Route selection: explicitly bind the provider and expand concrete skills using
  [route-policy](../aisoft-platform/references/route-policy.md). Claude/Cursor keep their SP default;
  a development-phase small does not acquire a ticket graph merely by using this adapter, and no small acquires
  Matt two-axis review that way.
- Execution views, resume receipts, final change BASE, findings and governance STOP/fresh-run use the shared execution
  adapter above. Its helper interfaces require runtime support; source text alone does not prove command availability.

The Matt skill, the session and the project agent never merge. Never deploy,
rewrite history, force-push, or silently switch to a different tracker or repository.

## v1.3.1 compatibility and explicit skill selection

The pinned release is v1.3.1 (`24fe0ef7737efae15c87225755e9f6f5965e4888`), with 37 unchanged upstream skill directories.
Verify the manifest before loading a skill. In an installed Codex home it is
`$HOME/.agents/vendor/mattpocock/current/manifest.json`; resolve the chosen manifest entry relative to that directory
and read its exact `SKILL.md` and referenced files. In a source-only session use
`codex/vendor/mattpocock/v1.3.1/manifest.json` in the current repository. Do not invent a slash-command alias.

- **Domain docs:** read `docs/agents/domain.md`. New projects use `GLOSSARY.md` for terminology and `docs/adr/` for
  decisions; large multi-context projects may add `GLOSSARY-MAP.md`. Existing `CONTEXT.md`/`CONTEXT-MAP.md` are read
  alongside the new files until their terminology, business rules, decisions and inbound links are accounted for.
  Conflicting definitions stop migration; do not rename files or discard rules automatically.
- **pr:** use its Summary / Evidence / Merge Danger structure to prepare a candidate body. Each observation names
  its SHA, command or artifact, and source/local/CI/installed/live layer. Missing Before evidence is explicit;
  unexecuted checks remain `NOT RUN`. This skill grants no push, PR, merge or deployment authority.
- **retro:** only an explicit request for Matt's retrospective authorizes loading the exact manifest-selected Matt
  file. The request may specify a session; otherwise use only the current one. Bare `retro` is ambiguous when
  gstack or a plugin also provides it: determine the requested source before invocation, never overwrite or rename
  upstream skills. Read the same pinned `writing-for-agents` reference directly if the provider has no skill-invocation capability.
  Return evidence-based improvement candidates for human review. Prefer existing deterministic checks for
  mechanical mistakes; reserve coding standards for judgement. Do not apply governance edits, widen access or
  start an autonomous retrospective loop.
- **implement-spec:** included for complete provenance, but its writing orchestration is disabled in governed
  projects. Keep the change worktree's single-writer frontier. It grants no reset, subagent merge, parallel writing,
  early PR or ticket-state projection; a different orchestration mode requires its own complex contract.

Codex's managed `.agents` snapshot and Claude's independent plugin are different installation surfaces. For Claude,
explicitly read the verified source path when reviewing this release; do not claim the plugin or its commands are
upgraded. Static front matter/path checks do not prove discovery or execution in either provider's fresh session.
Report untested provider-session behavior as `GAP`/`NOT RUN`.

The installer retains the old release and restores its owned entries with
`bash codex/install-skills.sh <target-home> --rollback`. Independent directories/plugins and the legacy skills.sh
lock remain untouched; that lock is not the authority for this managed snapshot. Real-host installation and rollback
still require their existing target-specific authorization; fixture success does not authorize a global update.
