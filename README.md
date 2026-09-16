# Rolling-Wave Engineering for Multica + OpenCode

This fork keeps the substantive upstream Rolling-Wave methods and rewrites their execution mechanics into seven dedicated OpenCode agent system prompts for a Multica squad.

| Agent prompt | Embedded phase |
| --- | --- |
| `agents/rolling-wave-lead.md` | `deliver-slice` |
| `agents/rolling-wave-shaper.md` | `shape-project` |
| `agents/rolling-wave-preparer.md` | `prepare-next-slice` |
| `agents/rolling-wave-critic.md` | independent project/contract critique |
| `agents/rolling-wave-implementer.md` | `implement-slice` |
| `agents/rolling-wave-finalizer.md` | `finalize-slice` |
| `agents/rolling-wave-completer.md` | `complete-slice` |

Each prompt preserves the upstream reasoning and quality gates while removing file-plan output, runtime method calls, model selection, and inline review fallbacks. A Multica execution contract maps project plans, slice plans, roadmap rows, and notes to Multica projects, repository resources, parent and child issues, stages, descriptions, comments, assignments, statuses, mentions, and run history.

Multica owns dispatch and lifecycle. The agents call the native `multica` CLI, while the daemon starts work after assignment and status transitions. There is no custom scheduler and no OpenCode CLI bridge.

The original phase skills remain in `skills/` as traceable source material. The generated prompts are built by:

```sh
python3 scripts/render-agent-prompts.py
```

Run the contract tests with:

```sh
node --test tests/*.test.mjs
```

See [the Multica-native architecture](docs/multica-native.md) and the original [Rolling-Wave Engineering rationale](docs/rolling-wave-agentic-engineering.md).

## Attribution

Adapted from [Rolling-Wave Engineering](https://github.com/rijkvanzanten/rolling-wave-engineering) by Rijk van Zanten. Upstream history and the MIT [LICENSE](LICENSE) are preserved.
