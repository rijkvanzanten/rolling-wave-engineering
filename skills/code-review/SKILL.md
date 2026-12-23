---
name: code-review
description: Review local git changes before opening a PR or merging. First review all local tracked and untracked files; if none exist, review the current branch against a requested base branch or the Git Town parent branch. Use zero to three review subagents only when risk, diff size, language specificity, or uncertainty justifies the token cost, then report high-confidence bugs, regressions, risky assumptions, and missing tests. Use when the user asks for code review, local review, branch sanity check, pre-PR review, or review of work-in-progress changes.
---

# Code Review

## Overview

Review read-only. Start locally and delegate only when independent review would improve confidence. Default to lightweight review. For requested depth, inspect more source context before adding reviewers.

## Scope

Determine review range in this order:

1. Check local tracked and untracked changes:

```bash
git diff --cached -U10
git diff -U10
git diff --cached --name-only
git diff --name-only
git ls-files --others --exclude-standard
```

2. If any staged tracked, unstaged tracked, or untracked files exist, review all of them as `local changes`.
   - Read untracked file contents directly or compare them against `/dev/null`.
3. With a clean worktree, use the requested base or, if unspecified, the Git Town parent (`git-town config get-parent "$(git rev-parse --abbrev-ref HEAD)"`), then `main`, then `origin/main`. If the requested base is invalid or no base resolves, ask for a valid base.
4. For branch review, compute `BASE=$(git merge-base HEAD "$BASE_BRANCH")` with the resolved branch. Inspect `git diff -U10 "$BASE" HEAD` and `git diff --name-only "$BASE" HEAD`. Stop if the merge base cannot be determined.

## Workflow

1. Identify intent, changed files and material risks. Trace affected callers, contracts and tests locally.
2. If useful and available, launch independent reviewers in parallel. Give each the relevant files, diff excerpts, contract, output requirements and one narrow focus. Continue locally if unavailable.
3. Verify returned claims against source before reporting. Release reviewers when supported.

## Sub-Agent Selection

Use 0-3 reviewers total. Do not spawn reviewers merely because a language matches. Pick the smallest reviewer set that addresses real risk:

- `0` reviewers: docs-only changes, tiny diffs, mechanical renames, obvious follow-up fixes, generated updates, or low-risk code where the local pass gives high confidence.
- `1` reviewer: normal non-trivial code change with one dominant risk or one language/framework-specific concern.
- `2` reviewers: meaningful behavior change with two independent risk areas, such as Rust API shape plus tests, Vue reactivity plus accessibility, or public API contract plus security.
- `3` reviewers: large/cross-module diffs, auth/security/data mutation, external APIs, migrations, concurrency, or explicit deep/adversarial review.

Prefer a language-specific reviewer when language/framework details are the dominant risk. Prefer generic risk reviewers when correctness, security, contracts, reliability, or testing are more important than language mechanics.

Use these plugin agents when available from the `rolling-wave-engineering` plugin:

- `correctness-reviewer`: default for behavior-changing code, logic, state, and regression risk.
- `testing-reviewer`: default when behavior changes, tests changed, or coverage is uncertain.
- `maintainability-reviewer`: default for non-trivial code changes or existing-file complexity.
- `typescript-reviewer`: when files include `.ts`, `.tsx`, or TypeScript blocks in Vue SFCs.
- `vue-reviewer`: when files include `.vue`, Vue composables, Pinia stores, Vue Router, or Nuxt files.
- `rust-reviewer`: when files include `.rs`, `Cargo.toml`, `Cargo.lock`, `build.rs`, Rust FFI/bindgen code, unsafe Rust, async Rust, or concurrency-heavy Rust.
- `security-reviewer`: when changes touch auth, permissions, public endpoints, secrets, user input, rendering untrusted content, or URL handling.
- `api-contract-reviewer`: when changes touch API routes, request/response types, serializers, exported types, or public interfaces.
- `reliability-reviewer`: when changes touch retries, timeouts, async handlers, jobs, cleanup, lifecycle, or error handling.
- `adversarial-reviewer`: when the diff is large or touches high-risk areas such as auth, data mutation, external APIs, or cross-cutting state.

Use these document/spec reviewers only when reviewing rolling-wave docs, specs, plans, or slice artifacts rather than code:

- `coherence-reviewer`
- `scope-guardian-reviewer`
- `feasibility-reviewer`
- `spec-flow-analyzer`

Fallback split when plugin agents are unavailable:

- Correctness and regressions
- Contracts and data flow
- Coverage and operational risk

For planning reviewers, include a `<review-context>` block with `Document type:` (requirements or plan) and `Origin:` (declared path or `none`). Accept their native reports and verify any candidate findings against the same evidence standard. Keep questions separate from defects.

Require each code reviewer to return a compact structured shape:

```json
{
  "reviewer": "agent-name",
  "findings": [
    {
      "severity": "P0|P1|P2|P3",
      "file": "path",
      "line": 42,
      "title": "short issue",
      "why": "why this matters",
      "confidence": "high",
      "pre_existing": false
    }
  ],
  "testing_gaps": [],
  "residual_risks": []
}
```

## Review Focus

Trace behavior changes through callers and data flow. Check edge cases, validation, authorization, errors, state, concurrency, compatibility and meaningful coverage gaps. Assign severity by demonstrated impact (P0 critical, P1 high, P2 moderate, P3 low). Treat unverified concerns as residual risks or testing gaps. Explain the missing evidence. Agreement alone does not confirm a defect.

## Output

Present findings first, ordered by severity. For each finding, include:

- Severity
- File reference and line reference when available
- Short explanation of the issue and why it matters

After findings, include:

- Open questions or assumptions, if any
- Brief change summary only if useful

Report only verified, high-confidence findings with a concrete failure mode. Check line references, merge duplicates, skip style-only comments, and separate pre-existing issues under `Pre-existing`. If none remain, say so. Mention material residual risks and testing gaps separately.

State the review mode explicitly: `local changes` or `branch changes against <base>`.
If untracked files exist in local changes mode, include them in a `Coverage / Scope` note and state that their contents were reviewed.
Include reviewer usage briefly: `Reviewers: 0 local-only`, `Reviewers: 1 <name>`, etc.
End with `Verdict: Ready`, `Verdict: Ready with fixes`, or `Verdict: Not ready`.

## Constraints

- Perform code review only.
- Do not modify files unless the user changes the task.
- Do not run tests or linters.
- Do not post to GitHub or any external system.
