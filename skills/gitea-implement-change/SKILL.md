---
name: gitea-implement-change
description: Compatibility adapter that delegates one contract-ready Gitea ticket to the complete Matt implement skill, including tests, review, and an auditable local commit. The session pushes and opens the PR only after the second confirmation; only a human merges. Never deploy.
---

# Implement one bounded change pass

1. Read `AGENTS.md`, the Issue contract and its mapped summary; for complex work and for a production small (#486; an undeclared phase counts as production) read the mapped spec and plan. An approved production small whose summary `required_docs` omits `plan` is a legacy contract (#486): implement it straight from its spec. Use fixed legacy basenames only for legacy summaries.
2. Refuse to guess when the contract is missing, contradictory, or requires a new material decision.
3. Invoke `$implement` for exactly the current frontier `Txx` from the plan; preserve its TDD, typecheck/test, full-suite and code-review workflow. A production small keeps the TDD and test steps but skips the code-review step unless its contract names `code-review` (#486).
4. Keep the diff inside Issue scope. A normal implementation worker must never edit any `AGENTS.md` that governs its current run, even when a complex spec names that file. A complex spec may authorize this worker only to produce a reviewable governance patch/proposal artifact; an independent controlled governance step that is not governed by the target file must apply it, and a fresh run must then validate and adopt it.
5. Other protected files—including non-governing Agent behavior, broker contracts, CI/deployment scripts, or shared platform instructions—may be modified only when an `effective_complexity: complex` spec explicitly lists the exact files and authorizes their change, verification, and rollback.
6. Add or update tests for changed behavior. Preserve the existing test runner and CI context.
7. For Prisma schema changes, create a backward-compatible migration; never use `prisma db push` or edit database files.
8. Run the assigned verification commands and return their real output summary.
9. Fix failures caused by this pass when the cause is clear and remains in scope. Do not weaken tests or hide errors.
10. Commit verified changes on the current exact `change/N-short-description`. Every commit subject contains `#N` and the assigned `Txx`;
    do not amend published history, create merge commits, rebase or change branches. Leave the worktree clean.
11. Return changed files, commands/results, remaining failures, root-cause hypothesis, commit SHA and whether another iteration is needed.
12. Do not push, change labels, open/merge PRs, or deploy from this pass. Remote mutation happens through the broker after the second confirmation, and only a human merges.
