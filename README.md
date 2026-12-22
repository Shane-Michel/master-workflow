# MASTER Workflow Kit for Codex

Give Codex a project workflow that checks its work and records where to resume.

## Quick Install

Open your project root in Codex and paste this prompt. No npm account or kit checkout is needed.

```text
Install MASTER Workflow here from https://github.com/Shane-Michel/master-workflow.
Find the latest stable GitHub release, excluding drafts and prereleases.
Download its matching kit ZIP and SHA-256 sidecar from that same release.
Require the ZIP name to be master-workflow- followed by the tag and .zip,
with .sha256 appended for the sidecar. Never use source archives or maintenance AGENTS.md.
Require one checksum naming that exact ZIP and verify its SHA-256 before
extracting only unique, regular top-level kit files into a fresh private
temporary directory outside this project. Check the manifest and version.
Follow the bundled QUICKSTART.md manual setup. Preflight all changes.
Stop without project changes on missing assets, failed checks, unsafe paths,
conflicts, custom workflow content or ambiguity. Preserve local rules and
line endings, respect overrides, back up privately before writing, install
the license notice and exclude private state from Git. Verify and report
changes and backups. No app edits, commits or publishing.
```

Start a fresh Codex session in the project and paste this read-only check.

```text
Without editing, first identify the root loader already active. Then read
the effective instructions and root MASTER.md. Report the active file,
MASTER version and one verification rule. Flag any uncertainty.
```

The prompt follows the [latest stable release](https://github.com/Shane-Michel/master-workflow/releases/latest). It needs both the kit ZIP and its matching SHA-256 file. If either asset is unavailable, use a trusted [local build](docs/MAINTAINERS.md#check-and-build) and [manual setup](docs/QUICKSTART.md#manual-setup).

## Terminal install

The npm name and publication are **unverified**. Use a reviewed local tarball now with Node.js 22.14+ and npm. From the project root, with the tarball in the parent directory, use a POSIX shell or PowerShell to preview and then confirm the installation.

```sh
npm exec --offline --yes --ignore-scripts --package="$PWD/../master-workflow-1.4.0.tgz" -- master-workflow init --dry-run
npm exec --offline --yes --ignore-scripts --package="$PWD/../master-workflow-1.4.0.tgz" -- master-workflow init
```

The first `--yes` is for npm. Append `--yes` after `init` for an unattended write. Start a fresh session and check the loader as above. See [commands and recovery](docs/QUICKSTART.md#terminal-setup) and [future npx examples](docs/MAINTAINERS.md#npm-release).

## Try it

[Fix a ticket counter with a failing regression first](docs/QUICKSTART.md#first-task) or [ask for a plan](docs/QUICKSTART.md#planning-and-steering). Check the inputs, diff, commands, results and anything left unverified. Larger tasks can use optional subagents and a local mission record. Model controls, delegation and native recovery depend on the client and permissions. Markdown cannot enforce tests or keep a session running.

[Quick start](docs/QUICKSTART.md) · [Python preview and update](docs/QUICKSTART.md#source-setup) · [Example files](examples/count-open) · [Troubleshooting](docs/QUICKSTART.md#troubleshooting)

[Changelog](docs/CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Maintainer guide](docs/MAINTAINERS.md) · [MIT license](LICENSE)

An independent community project by [Shane A. Michel](https://smws.us). No affiliation with or endorsement by OpenAI.
