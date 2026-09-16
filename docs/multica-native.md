# Multica-native Rolling-Wave Engineering

Rolling-Wave Engineering uses Multica as its operational source of truth and OpenCode agent prompts as its method source. The Multica issue tree contains only real planning units:

```text
project
└── program issue (assigned to Rolling-Wave Engineering squad)
    ├── slice 1 (assigned to the squad, stage 1)
    ├── slice 2 (assigned to the squad, stage 2)
    └── slice N (assigned to the squad, stage N)
```

Shaping, preparation, optional critique, implementation, finalization, and completion are runs and structured comments on the program or slice issue. They are not child issues. Keeping all slice phases on one issue preserves Multica's per-issue worktree/branch continuity and makes project progress reflect roadmap slices rather than internal workflow records.

The squad leader dispatches a member with one exact `mention://agent/<id>` comment on the current issue. The member posts its structured handoff without another mention; Multica automatically wakes the squad leader for a squad-member progress comment. Ownership stays with the squad. A pure ownership repair uses `--no-start` to avoid starting a duplicate run.

Every program and slice description includes a compact context packet:

- project, program, slice, and roadmap-stage IDs;
- exact dependency issue IDs and current phase;
- approved shape and readiness checkpoint comment IDs;
- acceptance criteria and verification plan;
- a repository matrix with resource ID, repository, execution mode, base/ref, branch, and commit.

Every phase handoff comment includes its stable dispatch key, phase, agent, run ID, input and output comment IDs, repository/branch/commit matrix, checks and exact results, unresolved items, and recommended next target. Agents always reload the issue, parent chain, comments, run history, project, and project resources because parent discussions are not assumed to enter a child run's context.

Agents use `backlog`, `todo`, `in_progress`, `in_review`, and `blocked`. `blocked` is reserved for work that cannot continue without a human decision, credential, access change, or external dependency. Only a human moves an issue to `done`.

There are three routine human checkpoints:

1. The lead posts the shaped finish line and roadmap on the program issue. The human approves by replying to that checkpoint comment.
2. The lead posts the prepared slice contract, optional critic findings, and verification plan. The human approves by replying to that checkpoint comment.
3. The completer posts the final acceptance packet. The human moves the slice to `done` or requests changes.

Intermediate approvals are replies, not `done` transitions. The reply wakes the squad-owned issue, the lead records its comment ID in the context packet, and the issue returns from `in_review` to `in_progress`. Critique runs only when the shape or contract is deep, risky, ambiguous, irreversible, or assumption-heavy. Extra checkpoints occur only for `blocked` work.

Program and slice creation is idempotent. Stable keys are stored in descriptions/comments and returned JSON IDs are reused. Squad lookup uses the exact stored UUID because names are not unique. Each repository has one canonical resource compatible with the daemon execution mode; a GitHub URL and local directory for the same checkout are not attached as competing workspaces.
