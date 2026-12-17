# Maintaining MASTER Workflow Kit

Read the user request, scoped instructions, relevant sources and working tree before editing. Preserve existing work and project rules. For coordinated work follow templates/MASTER.md, check .master/PROGRESS.md and reconcile the matching mission before assigning writes. These maintenance instructions stay in this repository.

## Sources and ownership

- Edit reusable orchestration only in templates/MASTER.md and the managed loader only in templates/AGENTS.addition.md. Generate the starter with scripts/kit.py. Keep project-specific guidance out of both.
- Review research against primary sources before changing workflow behavior. Record decisions, update docs and release.json together, and preserve previous baselines. Never edit dist directly.
- The lead owns integration, assignments, shared files, release output and progress. Each specialist owns the files and checks in its assignment. Use separate Git worktrees for concurrent writers when available. Otherwise agree on disjoint paths and serialize shared writes. Isolate temporary directories, ports and databases.
- Report interface or ownership changes before overlap. Hand back paths, revision or diff, verification commands and results, and open risks. The lead reruns checks on the integrated work.

## Verification

Run from the kit root with Python 3.10 or later. Start with the narrowest relevant unittest. Before handoff run all three commands.

| Command | Expected result |
| --- | --- |
| python3 scripts/kit.py validate | Static inputs and starter pass |
| python3 -m unittest discover -s tests -v | Disposable fixtures pass |
| python3 scripts/kit.py package | Reproducible version directory and ZIP |

Record tested inputs, failures and whether they predate the change, plus skipped checks and reasons. Release test resources. Use only disposable targets for update tests. Keep local evidence under .master/. A live mission needs separate evidence.

## Credentials and approvals

Use the approved credential store and least-privilege test accounts. Keep credentials, environment values and private data out of Git, instructions, logs and handoffs. Redact test evidence. Ask before privileged or destructive operations and before changing existing Codex configuration or agent instructions. Do not push, publish or apply to a real project without explicit scope.
