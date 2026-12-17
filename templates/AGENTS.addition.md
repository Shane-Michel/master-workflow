<!-- BEGIN MASTER WORKFLOW -->
## Autonomous mission workflow

For implementation, repair, verification, and continuation of project work, read
`MASTER.md` in this project's root before planning or editing. Follow its
orchestration and recovery workflow while preserving all other instructions in
this file, applicable scoped repository rules, and the current user's requirements.
If `MASTER.md` is missing or unreadable, report that fact and continue only work
that can be done correctly under the available instructions. Do not invent it.

The main thread coordinates the mission. Proactively delegate independent work to
real native subagents when useful and supported, using the available models and
reasoning controls. When a capability is unavailable, use MASTER's documented
fallback and report the limitation. No additional configuration file is required.

A subagent given a bounded assignment follows the worker contract in `MASTER.md`.
Return its mission, task, and assignment IDs with evidence. Do not launch another
master, recreate the full mission, or edit shared orchestration state.

For a continuation, reconcile the matching `.master/missions/<mission-id>/`
records with the actual workspace and live activity before assigning writes.
Preserve completed work, user corrections, authorization scope, and cumulative
limits. Check actual results before accepting completion, and leave a recoverable
checkpoint when interrupted.
<!-- END MASTER WORKFLOW -->
