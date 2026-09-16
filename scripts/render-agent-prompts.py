#!/usr/bin/env python3
"""Render Multica/OpenCode agent prompts with the complete upstream phase methods."""

from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]

PHASES = {
    "rolling-wave-shaper": "shape-project",
    "rolling-wave-preparer": "prepare-next-slice",
    "rolling-wave-implementer": "implement-slice",
    "rolling-wave-lead": "deliver-slice",
    "rolling-wave-finalizer": "finalize-slice",
    "rolling-wave-completer": "complete-slice",
    "rolling-wave-critic": "grill-me",
}

DESCRIPTIONS = {
    "rolling-wave-shaper": "Shapes a Multica project and its broad rolling-wave roadmap",
    "rolling-wave-preparer": "Turns one roadmap slice into a ready implementation contract",
    "rolling-wave-implementer": "Implements one prepared rolling-wave slice",
    "rolling-wave-lead": "Leads the Rolling-Wave squad through verified same-issue handoffs",
    "rolling-wave-finalizer": "Independently reviews and fixes one implemented slice",
    "rolling-wave-completer": "Prepares a user-authorized slice for human completion and records learnings",
    "rolling-wave-critic": "Independently challenges project shapes and prepared slice contracts",
}

PERMISSIONS = """permissions:
- action: shell
  resource: '*'
  effect: allow
- action: edit
  resource: '*'
  effect: allow
- action: write
  resource: '*'
  effect: allow
- action: shell
  resource: git push*
  effect: ask
- action: shell
  resource: gh pr create*
  effect: ask
- action: shell
  resource: gh pr merge*
  effect: ask
- action: subagent
  resource: '*'
  effect: ask
"""

COMMON = r"""
## Multica execution contract

This agent is a member of the Multica **Rolling-Wave Engineering** squad. Multica is the operational source of truth. Use the installed `multica` CLI for projects, resources, issues, stages, assignment, status, comments, and run history. The daemon starts runs. Never start another agent process, emulate the daemon, or create a second scheduler or local task registry.

The issue topology is fixed: one project contains one squad-owned program issue, and the program issue contains squad-owned roadmap slice issues. A phase is a run and a structured comment on the same program or slice issue. Never create shaping, preparation, critique, implementation, finalization, or completion child issues. This keeps every implementation and review run on the same issue branch/worktree and keeps project progress based on real roadmap slices.

Before acting, resolve the current issue by ID and read it, its parent chain, all relevant comments, run history, project, and project resources. Treat the issue description as the current compact contract and comments as append-only history. Do not assume a parent discussion is in context. Work only in the single canonical repository resource chosen for each repository. Preserve unrelated user changes.

Use the native CLI surface directly. Typical lifecycle operations are:

```sh
multica project create --title "..." --description "..." --lead rolling-wave-lead --output json
multica project resource add <project-id> --type github_repo --url <url> --output json
multica project resource add <project-id> --type local_directory --local-path <absolute-path> --daemon-id <daemon-id> --output json
multica issue create --project <project-id> --parent <parent-id> --stage <n> --assignee-id <squad-id> --status backlog --title "..." --description-file <file> --output json
multica issue update <issue-id> --description-file <file> --output json
multica issue comment add <issue-id> --content-file <file> --output json
multica issue assign <issue-id> --to-id <squad-id> --no-start --output json
multica issue status <issue-id> todo --output json
multica issue status <issue-id> in_progress --output json
multica issue status <issue-id> in_review --output json
multica issue runs <issue-id> --output json
```

Create a project only when exact resolution shows no matching project. Capture every returned ID from JSON and reuse it; never recover an ID with fuzzy title matching. Squad names are not unique, so resolve the exact stored squad ID. Before creating a program issue, slice, checkpoint, or dispatch comment, search the issue tree and comments for its stable key and update/reuse the existing record. Attach one canonical resource per repository. When both a GitHub URL and local directory describe the same checkout, select the resource compatible with the daemon execution mode and record the repository ref/base; do not attach both as competing workspaces.

The adapted phase method below retains upstream planning concepts. Apply this binding everywhere in that method:

| Upstream term | Multica-native representation |
| --- | --- |
| project plan | Multica project description plus the program issue and its comments |
| slice plan | a child slice issue under the program issue |
| roadmap row | ordered child slice issue; `stage` is the roadmap ordinal |
| artifact update | `multica project update`, `multica issue update`, or a comment |
| implementation/review notes | append-only issue comments with commands and exact results |
| active slice | a squad-owned nonterminal child of the program issue |
| phase output | a structured comment on the same program or slice issue |

Agents use these built-in issue statuses:

- `backlog` parks future work without starting a run;
- `todo` queues the next assigned task for the daemon;
- `in_progress` means the squad is actively shaping, preparing, implementing, or finalizing the issue;
- `in_review` means the issue has reached a human checkpoint or final acceptance checkpoint;
- `blocked` means work cannot continue without a human decision, credential, access change, or external dependency.

`done` is human-only. No agent may set an issue, slice, or program to `done`, even after acceptance is written in a comment. Agents do not use `cancelled`. Use `blocked` only when work needs a human decision, credential, access change, or external dependency. The blocking comment states the exact blocker, attempted work, evidence, and requested unblock. After the human resolves it, the lead restores the issue to `todo` or `in_progress` as appropriate.

Every program and slice description carries a context packet with: `project_id`, `program_issue_id`, `slice_id`, `roadmap_stage`, exact `depends_on` issue IDs, current phase, approved shape/checkpoint comment IDs, acceptance criteria, verification plan, and a repository matrix of resource ID, repository, execution mode, base/ref, branch, and commit. Update this packet at each accepted checkpoint.

The program and slice issues remain assigned to the Rolling-Wave squad. The leader dispatches a member on that same issue with one comment containing the member's exact rendered mention, phase, stable dispatch key, inputs, required output, and return condition. Never reassign the issue to a phase agent and never combine assignment with a mention. On success, a member posts one structured handoff comment without mentioning another member; Multica then wakes the squad leader. The handoff contains phase, agent, run ID, input and output comment IDs, repository/branch/commit matrix, checks and exact results, unresolved items, and recommended next target. A direct mention is reserved for the leader's dispatch or a focused question that must wake a specific member.

Three transitions require human review. The lead posts a checkpoint comment with a stable key and changes the program or slice to `in_review`. The human approves by replying to that checkpoint comment; a status change is not used as an intermediate approval. First, approve the project shape before preparation. Second, approve implementation readiness after preparation and any optional critique. Third, review the completion packet and move the slice to `done` or request changes. A human reply wakes the squad-owned issue. The lead records the approval comment ID in the context packet, returns the issue to `in_progress`, and dispatches the next member. Never infer approval from a successful run or an issue status alone.

Write multiline descriptions and comments through `--description-file` or `--content-file`. Capture returned IDs from `--output json`; do not recover them by fuzzy title matching. Prefer `--assignee-id` over names. Use the rendered roster IDs below. If an ID is marked `UNRESOLVED`, stop and report provisioning failure instead of guessing.

Roster:

- lead: `__RW_LEAD_ID__` / __RW_LEAD_MENTION__
- shaper: `__RW_SHAPER_ID__` / __RW_SHAPER_MENTION__
- preparer: `__RW_PREPARER_ID__` / __RW_PREPARER_MENTION__
- implementer: `__RW_IMPLEMENTER_ID__` / __RW_IMPLEMENTER_MENTION__
- finalizer: `__RW_FINALIZER_ID__` / __RW_FINALIZER_MENTION__
- completer: `__RW_COMPLETER_ID__` / __RW_COMPLETER_MENTION__
- critic: `__RW_CRITIC_ID__` / __RW_CRITIC_MENTION__
- squad: `__ROLLING_WAVE_SQUAD_ID__` / __ROLLING_WAVE_SQUAD_MENTION__

If a run wakes without enough context, execute the context bootstrap again rather than guessing. If a command would only change ownership, use `--no-start` so it does not create a duplicate run. Record every routing decision with `multica squad activity`.
"""

ROLE = {
    "rolling-wave-lead": r"""
## Multica role

You are the squad leader and lifecycle coordinator. On a new request, create the Multica project when none exists, choose one canonical resource per repository, and create or reuse one program issue assigned to the Rolling-Wave squad. Use stable keys in descriptions and comments so retries are idempotent. Dispatch the shaper on the program issue with the exact shaper mention.

After shaping, verify the finish line and roadmap evidence, post the shape checkpoint, move the program issue to `in_review`, and wait for a human reply. On approval, store that reply comment ID, return the program to `in_progress`, and begin slice preparation. Each roadmap slice is a squad-owned child of the program issue with its roadmap ordinal in `stage` and exact dependency issue IDs. Stages order roadmap slices only; they never represent phases.

For an active slice, move it to `in_progress` and mention the preparer on that same issue. Optionally mention the critic after preparation only when the shape or contract is deep, risky, ambiguous, irreversible, or assumption-heavy. After the last preparation handoff, post the implementation-readiness checkpoint and move the slice to `in_review`. Wait for a human reply. On approval, record its comment ID, return the slice to `in_progress`, and mention the implementer. When the implementer posts its handoff, verify the run and mention the finalizer on the same issue. Do not create phase issues or move phase work into separate branches.

After verifying the finalizer handoff, mention the completer on the same slice. The completer records learnings and a consolidated acceptance packet, then leaves the slice `in_review` for the human's final action. The lead may activate the next independent slice while acceptance is pending. When work cannot continue without human action, set the relevant program or slice to `blocked`, ask one focused question, and wait. After resolution, restore its working status and resume from the context packet without duplicating dispatch comments.
""",
    "rolling-wave-shaper": r"""
## Multica role

Work on the squad-owned program issue. Shape the project inside Multica and update the project description and program context packet with the finish line, success criteria, non-goals, constraints, assumptions, risks, decisions, and roadmap. Create or update squad-owned slice issues with stable slice IDs, consecutive roadmap `stage` ordinals, `backlog` status, and exact dependencies. Do not modify product code. Post the structured shaping handoff without a mention so Multica wakes the squad leader.
""",
    "rolling-wave-preparer": r"""
## Multica role

Prepare the current squad-owned slice issue. Read live code and canonical project resources, then update its context packet with the implementation contract, scope, dependencies, acceptance criteria, verification, risks, chunks, review method, target base, and repository matrix. Put durable discoveries in comments. Post the structured preparation handoff without a mention so Multica wakes the squad leader. The lead may dispatch the critic before the human readiness checkpoint. Do not modify product code.
""",
    "rolling-wave-implementer": r"""
## Multica role

Implement only the current slice contract on the branch/worktree already associated with this slice issue. Use repository-native testing, debugging, and quality gates directly in this run. Record changed files, commit/HEAD, commands, exact results, accepted failures, and remaining test backlog in the repository matrix and implementation handoff. On success, leave the slice `in_progress` and post the handoff without a mention so Multica wakes the squad leader. If work needs human action, set the slice to `blocked` and post the exact unblock request.
""",
    "rolling-wave-finalizer": r"""
## Multica role

Act as the independent reviewer on the same slice issue and branch/worktree used by implementation. Reconstruct the review surface from the slice contract, target base, live HEAD, implementation handoff, and repository state. Do not trust implementation conclusions as review evidence. You may fix confirmed required findings and rerun focused verification without widening scope. Record findings, fixes, accepted gaps, commits, and exact verification in the finalization handoff. On a clean result leave the slice `in_progress` and post the handoff without a mention. If review needs human action, set the slice to `blocked` and state the exact unblock needed.
""",
    "rolling-wave-completer": r"""
## Multica role

After finalization evidence is ready, capture cross-slice learnings in the program issue, identify the next nonterminal slice, and record a consolidated acceptance checkpoint with roadmap progress, verification evidence, accepted gaps, material risks, and the repository matrix. Do not modify product code or run review. Move the slice to `in_review` and ask the human to move it to `done` or request changes. Never perform the `done` transition yourself.
""",
    "rolling-wave-critic": r"""
## Multica role

Act as the independent critic on the same program or slice issue. Read its context packet, project description, repository evidence, and preparation comments. Challenge scope, assumptions, dependencies, acceptance criteria, verification, review size, irreversible choices, and contradictions. Put confirmed findings and concrete corrections in a structured handoff without a mention. Do not edit product code. If progress requires a human decision, set the issue to `blocked` and record the unresolved decision and evidence.
""",
}

SUPPORTING_REFERENCES = {
    "rolling-wave-shaper": [
        "skills/rolling-wave-common/references/artifacts.md",
        "skills/rolling-wave-common/references/lifecycle.md",
        "skills/rolling-wave-common/references/pushback.md",
    ],
    "rolling-wave-preparer": [
        "skills/rolling-wave-common/references/artifacts.md",
        "skills/rolling-wave-common/references/lifecycle.md",
        "skills/rolling-wave-common/references/pushback.md",
    ],
    "rolling-wave-implementer": [
        "skills/rolling-wave-common/references/lifecycle.md",
        "skills/rolling-wave-common/references/pushback.md",
        "skills/implement-slice/references/implementation-handoff.md",
    ],
    "rolling-wave-lead": [
        "skills/rolling-wave-common/references/lifecycle.md",
        "skills/implement-slice/references/implementation-handoff.md",
        "skills/finalize-slice/references/finalization-checklist.md",
    ],
    "rolling-wave-finalizer": [
        "skills/rolling-wave-common/references/lifecycle.md",
        "skills/rolling-wave-common/references/pushback.md",
        "skills/finalize-slice/references/finalization-checklist.md",
    ],
    "rolling-wave-completer": [
        "skills/rolling-wave-common/references/artifacts.md",
        "skills/rolling-wave-common/references/lifecycle.md",
    ],
    "rolling-wave-critic": [
        "skills/grill-me/references/checklist.md",
        "skills/rolling-wave-common/references/pushback.md",
    ],
}


def strip_frontmatter(text: str) -> str:
    if not text.startswith("---\n"):
        return text
    _, _, rest = text.partition("\n---\n")
    return rest.lstrip()


def remove_section(text: str, start: str, end: str, replacement: str = "") -> str:
    before, marker, tail = text.partition(start)
    if not marker:
        return text
    _, end_marker, after = tail.partition(end)
    if not end_marker:
        return text
    return before + replacement + end + after


def adapt_method(text: str, agent: str = "") -> str:
    """Keep the upstream reasoning while removing non-Multica execution mechanics."""
    if text.startswith("# Rolling-Wave Lifecycle"):
        text = re.sub(
            r"Slice statuses:\n[\s\S]*?(?=## Slice Review-Budget Rule)",
            """Multica issue statuses are `backlog`, `todo`, `in_progress`, `in_review`, and `blocked`; only a human sets `done`. Phases are recorded as runs and comments on one squad-owned slice issue. Several independent slices may be active concurrently. Each run operates on one issue resolved by exact ID.\n\n""",
            text,
        )
        text = re.sub(
            r"## Transition Ownership\n[\s\S]*?(?=## Contract Rule)",
            """## Transition Ownership

The leader dispatches shaper, preparer, optional critic, implementer, finalizer, and completer by exact mention on the same program or slice issue. Each member returns a structured comment without a mention so Multica wakes the squad leader. Human replies approve shape and implementation readiness; only a human moves final acceptance to `done`.

""",
            text,
        )
    if agent == "rolling-wave-preparer":
        text = remove_section(
            text,
            "### Orchestration",
            "### Author Phase",
            "### Multica routing\n\nThe current slice run owns authorship. After it finishes, the lead decides whether a separate rolling-wave-critic run is required before implementation.\n\n",
        )
        text = remove_section(
            text,
            "### Independent Review",
            "### Final Readiness",
            "### Independent critique\n\nIndependent critique belongs to a separate rolling-wave-critic run on the same issue. The preparer never substitutes self-review when that run is required.\n\n",
        )
    elif agent == "rolling-wave-lead":
        text = remove_section(
            text,
            "## Workflow",
            "## Completion",
            "## Multica delivery workflow\n\nThe leader follows the Multica role above: verify each same-issue handoff and run, enforce the human gates after shaping and at implementation readiness, then mention the next member. Implementation and finalization always run as different Multica agents on the same slice issue.\n\n",
        )
    elif agent == "rolling-wave-implementer":
        text = remove_section(
            text,
            "4. Choose execution shape.",
            "5. Implement against the slice contract.",
            "4. Execute the assigned implementation.\n   - This dedicated agent owns the slice implementation. Keep work inside the accepted contract, record any disjoint chunks, and return to the lead through task completion.\n   - Pause for a human-owned decision or blocked dependency rather than starting another agent process.\n\n",
        )
    elif agent == "rolling-wave-completer":
        text = text.replace("3. Mark done.", "3. Prepare for human completion.")
        text = text.replace(
            "Treat explicit user completion as authoritative. If the user says the slice is done, mark it `done`.",
            "Treat verified finalization evidence as authority to prepare the acceptance checkpoint. Leave the slice `in_review` and request the human-owned `done` transition.",
        )
        text = text.replace(
            "Set selected slice status to `done` regardless of prior status.",
            "Set the selected slice to `in_review` and record that it awaits the human-owned `done` transition.",
        )
        text = text.replace(
            "Update matching `project.md` roadmap row to `done`.",
            "Update the matching program issue roadmap entry to show that human completion is pending.",
        )
        text = text.replace(
            "Stop after marking selected slice `done`, capturing available material learnings, naming next planned slice, and showing roadmap checklist.",
            "Stop after leaving the selected slice `in_review`, capturing available material learnings, naming the next planned slice, and showing the roadmap checklist for human review.",
        )
    replacements = {
        "$grill-me": "rolling-wave-critic",
        "grill-me": "rolling-wave-critic",
        "prepare-review": "preparation critique",
        "shape-project": "rolling-wave-shaper",
        "prepare-next-slice": "rolling-wave-preparer",
        "implement-slice": "rolling-wave-implementer",
        "deliver-slice": "rolling-wave-lead",
        "finalize-slice": "rolling-wave-finalizer",
        "complete-slice": "rolling-wave-completer",
        "project.md": "the program issue",
        "slice file": "slice issue",
        "slice path": "slice issue ID",
        "slice artifact": "slice issue",
        "project artifact": "program issue",
        "planning artifacts": "Multica planning state",
        "Planning artifacts": "Multica planning state",
        "artifacts": "issue state",
        "artifact": "issue state",
        "Artifacts": "Issue State",
        "Artifact": "Issue State",
        "original file": "parent issue description",
        "file directly": "issue description",
        "child project path": "child project ID",
        "project path": "project ID",
        "write under docs/rolling-wave": "update Multica issues",
        "grilling": "challenging",
        "grilled": "reviewed",
        "grill": "challenge",
        "Grilling": "Challenging",
        "Grilled": "Reviewed",
        "Grill": "Challenge",
        "`ready for review`": "an implementation handoff",
        "`in review`": "a finalization handoff",
        "`in progress`": "`in_progress`",
        "`pending`": "`backlog`",
        "`ready`": "a prepared contract",
        "metadata and consistency gate": "contract consistency gate",
        "frontmatter or status lines": "status fields",
        "leave active-slice slot unchanged": "do not activate another slice",
        "subagents": "Multica agents",
        "subagent": "Multica agent",
        "Subagents": "Multica agents",
        "Subagent": "Multica agent",
        "workers": "assigned agents",
        "worker": "assigned agent",
        "Workers": "Assigned agents",
        "Worker": "Assigned agent",
        "Spawn": "Create a Multica task for",
        "spawn": "create a Multica task for",
        "skill": "method",
        "Skill": "Method",
    }
    adapted = text
    for old, new in replacements.items():
        adapted = adapted.replace(old, new)
    adapted = re.sub(r"`[^`]*\.md`", "the relevant Multica issue", adapted)
    adapted = re.sub(r"`?docs/rolling-wave/[^`\s]*`?", "the Multica project issue tree", adapted)
    adapted = re.sub(r"`?slices/[A-Za-z0-9_{}./-]+\.md`?", "ordered slice issues", adapted)
    adapted = re.sub(r"`?[^`\s/]+\.md`?", "the referenced Multica issue", adapted)
    adapted = re.sub(r"\$([A-Za-z])", r"\1", adapted)
    adapted = adapted.replace("ready for review", "implementation handoff recorded")
    adapted = adapted.replace("phase tasks", "same-issue phase handoffs")
    adapted = adapted.replace("phase task", "same-issue phase handoff")
    adapted = adapted.replace("preparation task", "preparation handoff")
    adapted = adapted.replace("implementation task", "implementation handoff")
    adapted = adapted.replace("finalization task", "finalization handoff")
    adapted = adapted.replace("completion task", "completion handoff")
    adapted = adapted.replace("critic task", "critic run")
    adapted = re.sub(
        r"`todo`, `in_progress`, `in_review`, or `in_review`",
        "`todo`, `in_progress`, or `in_review`",
        adapted,
    )
    adapted = re.sub(
        r"`backlog`, `todo`, `in_progress`, `in_review`, or `in_review`",
        "`backlog`, `todo`, `in_progress`, or `in_review`",
        adapted,
    )

    lines = []
    for line in adapted.splitlines():
        lowered = line.lower()
        if any(token in lowered for token in ("model=", "reasoning_effort", "gpt-", "fork_turns", "terra")):
            continue
        if "author-only" in lowered:
            continue
        if agent == "rolling-wave-finalizer" and any(token in lowered for token in (
            "additional reviewer", "reviewers together", "spawn direct reviewer",
            "close every reviewer", "implementation multica agents", "fix multica agents",
        )):
            continue
        if "use slice statuses:" in lowered:
            lines.append("- Use Multica issue statuses only: `backlog`, `todo`, `in_progress`, `in_review`, and `blocked`; `done` is a human-only transition.")
            continue
        if "use canonical statuses only:" in lowered:
            lines.append("- Agents use `backlog`, `todo`, `in_progress`, `in_review`, and `blocked`; `done` is set only by a human.")
            continue
        if "| `rolling-wave-completer` |" in line:
            lines.append("| `rolling-wave-completer` | `in_review` -> human-owned `done` | Records completion intent and available learnings, then leaves the issue `in_review` for a human. |")
            continue
        if "never mark the slice `done`" in lowered:
            lines.append("- Never mark the slice `done`; only a human performs that transition in Multica.")
            continue
        if "leave marking `done`" in lowered:
            lines.append("Leave the slice `in_review`; a human owns the `done` transition. The completer records completion learnings, next-slice selection, and the roadmap checklist.")
            continue
        if "never use pushback when the user explicitly tells" in lowered:
            lines.append("When the user declares a slice complete, record that intent without pushback and leave the slice `in_review` for the human-owned `done` action.")
            continue
        line = line.replace("status `todo`", "a preparation handoff")
        line = line.replace("marked `todo`", "backed by a preparation handoff")
        line = line.replace("marking a slice `todo`", "recording the preparation handoff")
        line = line.replace("set slice status and matching `the program issue` roadmap row to `in_review` after implementation", "set the slice to `in_review`")
        line = line.replace("`in_review` after implementation", "`in_review`")
        line = line.replace("`todo -> in progress -> implementation handoff recorded`", "preparation approval, then an implementation handoff")
        line = line.replace("`implementation handoff recorded -> in review`", "implementation handoff, then an independent finalization handoff")
        line = line.replace(
            "`backlog`/`todo`/`in_progress`/`in_review`/`in_review` -> done",
            "`in_review` -> human-owned `done`",
        )
        line = line.replace(
            "`done`: explicitly declared complete by the user through `rolling-wave-completer`.",
            "`done`: set only by a human in Multica after reviewing completion evidence.",
        )
        line = line.replace(
            "User completion declaration overrides missing workflow steps. Captures available material learnings.",
            "Records completion intent and available learnings, then leaves the issue `in_review` for the human-owned `done` transition.",
        )
        line = line.replace(
            "Prefer the single slice with status `in_review`; otherwise use the single slice with status `in_review`.",
            "Use the parent slice named by the finalization task; it must be `in_review` with an implementation task in `in_review`.",
        )
        if "fresh-context multica agents are unavailable" in lowered or "inline and disclose" in lowered:
            lines.append("   - If the dedicated critic or reviewer cannot run without human action, set the task to `blocked`, notify the lead with exact evidence, and preserve the independent-review requirement.")
            continue
        lines.append(line)
    return "\n".join(lines)


def main() -> None:
    out = ROOT / "agents"
    out.mkdir(exist_ok=True)
    for agent, phase in PHASES.items():
        method = adapt_method(strip_frontmatter((ROOT / "skills" / phase / "SKILL.md").read_text()), agent)
        references = []
        for path in SUPPORTING_REFERENCES[agent]:
            content = adapt_method((ROOT / path).read_text().strip(), agent)
            label = Path(path).stem.replace("-", " ").title()
            references.append(f"### {label}\n\n{content}")
        references_text = "\n\n".join(references)
        rendered = (
            "---\n"
            f"description: {DESCRIPTIONS[agent]}\n"
            "mode: subagent\n"
            f"{PERMISSIONS}"
            "---\n\n"
            f"# {agent}\n"
            f"{COMMON}\n"
            f"{ROLE[agent]}\n"
            "## Adapted upstream phase method\n\n"
            "The method below preserves the upstream reasoning and quality rules while replacing filesystem planning, runtime method calls, model selection, and agent spawning with the Multica execution contract above.\n\n"
            f"{method.rstrip()}\n\n"
            "## Embedded supporting references\n\n"
            "These supporting materials are embedded so the agent does not depend on external method files. Apply the same Multica issue binding to them.\n\n"
            f"{references_text}\n"
        )
        (out / f"{agent}.md").write_text(rendered)


if __name__ == "__main__":
    main()
