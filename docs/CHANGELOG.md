# MASTER workflow history

## 1.5.0 (2026-12-25)

- Review engineering quality separately from behavior. Ground findings in the project and identify self-review when a separate reviewer is unavailable.
- Adapt checks to valid interfaces while keeping expected results fixed. Inspect acceptance test changes and respect protected evaluation data.
- Prefer supported native effort controls for authorized overrides. Keep existing settings by default.
- Track pending jobs through completion. Reconcile the original operation before retrying and confirm who owns shared work after switching sessions.
- Keep the loader, installer behavior, operating limits and schema 2 unchanged. Existing missions need no migration, new configuration or additional agents.

## 1.4.2 (2026-12-22)

- Apply the same safe shutdown steps to user stops and mission deadlines or budgets. Preserve distinct pause and limit states and report workers or processes whose shutdown cannot be confirmed.
- Locate conflicting references outside the managed block without quoting local instructions. Explain how to reconcile older installations and protect tracked mission records before retrying.
- Keep the managed loader, operating limits and schema 2 unchanged. Existing missions need no conversion.

## 1.4.1 (2026-12-22)

- Show `npx master-workflow@latest init` in both the npm and GitHub READMEs. Keep offline setup available.
- Update the quick start and maintainer guide for the published package. The CLI, loader, workflow rules and state schema are unchanged. No migration is needed.

## 1.4.0 (2026-12-22)

- Add a verified ZIP install prompt and a standalone Node installer with preview, diagnostics, upgrades, private backups and selective removal.
- Generate a SHA-256 sidecar and check the packed CLI against the ZIP. Keep Python and manual setup available.
- Only the date and version metadata changed in MASTER. The loader, orchestration rules and schema 2 stay the same. Existing missions need no migration.

## 1.3.0 (2026-12-18)

- Respect planning-only requests in the loader and MASTER. Carry the accepted plan into authorized implementation, including in a fresh chat.
- Use the active Persistent or Goal mode when available. Ordinary sessions retain file-based recovery. Recheck the current objective, runtime settings, permissions and live work before resuming.
- Prefer suitable inherited worker settings. Distinguish model defaults, role overrides, fixed effort and confirmed settings.
- Apply user corrections to outstanding work and reopen affected checks and reviews. Answer status questions without abandoning the mission.
- Honor pause, stop and resource limits across continuations. An unsandboxed retry requires separate approval.
- Preserve schema 2, mission history, operating limits and selective delegation. Update both MASTER and the managed loader. No migration, extra service or configuration is required.

## 1.2.1 (2026-12-17)

- First public release. Includes the MIT notice and its SHA-256 digest in the bundle.
- Adds manual and source setup, a ticket counter example, recovery instructions and CI.
- Keeps the same workflow, loader, operating limits and state schema 2. Existing missions need no migration.

## 1.2 (2026-12-13)

- Separate product results from evidence of required process steps so skipped tests or missing review cannot silently pass.
- Distinguish worker creation from completion, reconcile duplicate events and check effort independently of model choice.
- Preserve verified candidates before risky repairs. Read back checkpoints and reconcile steering and environment changes on resume.
- Retain state schema 2, existing mission history, loader, limits and authorization boundaries. No new configuration, event stream or state files required.

## 1.1 (2026-11-28)

| Area | Version 1.1 improvement |
| --- | --- |
| Entry point | A marked, replaceable workflow section explicitly loads project-root MASTER.md. The starter and addition contain the same block. |
| Specialists | Task-specific briefs support exploration, architecture, implementation, data/schema, QA, security review, and documentation without a permanent agent registry. |
| Model selection | Preserves capability-aware routing and requested-versus-confirmed settings. Adds explicit respect for the user's parent model and runtime override restrictions. |
| Assignment identity | Every attempt gets an assignment ID in the brief, state, and result. Late or duplicate replies must be reconciled before acceptance. |
| Completion | Worker completion moves a task into VERIFYING. The master checks the actual work before marking it DONE. |
| Session identity | Stores native identifiers and their types when exposed; keeps them distinct from shell/process handles. Unknown values remain unknown. |
| Checkpoints | Evidence precedes the state commit. Increasing checkpoint sequences, a previous valid state, validation, and atomic replacement where supported improve recoverability. |
| Verification freshness | Records the actual check, result, time, environment, and tested revision or input fingerprint. Relevant later changes reopen affected acceptance criteria. |
| Resume | Matches the native session and project when possible, then reconciles current files, live activity, assignments, permissions, and evidence before assigning writes. |
| Portable fallback | Matching mission files provide recovery when native session data cannot be used. No process or worker resurrection is assumed. |
| External actions | Records intent and observed outcome for authorized actions to reduce accidental replay after interruption. |
| Existing missions | State schema 2 is an additive migration. Version 1 data, unknown fields, counters, deadlines, and acceptance history are preserved. |
| Quick start | Adds clear existing-project versus new-project installation, capability checks, and exact-session recovery guidance. Removes the optional config merge step. |

The kit import preserves the orchestration instructions and loader byte for byte. The generated bundle adds a checksum manifest and updates the guide’s file list. The historical patch stays with the source archive.
