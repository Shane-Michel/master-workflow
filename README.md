# MASTER Workflow Kit for Codex

**Before** you ask Codex to fix a ticket counter that misses uppercase statuses. The original test still passes, so it tells you little about the fix.

**With MASTER** you ask for the failing case first. You should get the input that reproduced the bug, a focused diff, the commands and results for both cases, and a record of anything left unchecked. [Try it with three sample tickets](docs/QUICKSTART.md#first-task).

MASTER is a set of reusable project instructions for developers who want Codex to plan work, coordinate optional subagents, verify changes and resume interrupted tasks. A small fix can stay in one chat. For a larger feature, a separate reviewer can check the diff while the lead tracks what remains.

## Try it in a disposable folder

1. Download [master-workflow-v1.2.1.zip](https://github.com/Shane-Michel/master-workflow/releases/download/v1.2.1/master-workflow-v1.2.1.zip) from the [release](https://github.com/Shane-Michel/master-workflow/releases/tag/v1.2.1). Extract it **outside** your project.
2. For an empty project, copy `MASTER.md` and the ZIP’s `AGENTS.md` into its root. Save the included `LICENSE` as `licenses/MASTER-Workflow-Kit.txt`. For existing instructions, [merge the marked block](docs/QUICKSTART.md#manual-setup) to keep your rules. This repository’s own `AGENTS.md` is for kit maintenance.
3. Open a fresh Codex session there. Run the [read-only check](docs/QUICKSTART.md#check-the-loader) before asking for edits.

[Quick start](docs/QUICKSTART.md) · [Python preview and update](docs/QUICKSTART.md#source-setup) · [Example files](examples/count-open) · [Troubleshooting](docs/QUICKSTART.md#troubleshooting)

The files work as instructions. Delegation, parallel work, model selection and native session recovery depend on the client and permissions. You need an active runtime to continue work. Markdown cannot enforce tests, run a background service or restart Codex.

[Changelog](docs/CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Maintainer guide](docs/MAINTAINERS.md) · [MIT license](LICENSE)

An independent community project by [Shane A. Michel](https://smws.us). No affiliation with or endorsement by OpenAI.
