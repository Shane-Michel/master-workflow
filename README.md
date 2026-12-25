# MASTER Workflow Kit for Codex

[![npm weekly downloads](https://img.shields.io/npm/dw/master-workflow?label=npm%20weekly%20downloads)](https://www.npmjs.com/package/master-workflow)
[![npm total downloads (last 18 months)](https://img.shields.io/npm/d18m/master-workflow?label=npm%20total%20downloads%20%2818%20mo%29)](https://www.npmjs.com/package/master-workflow)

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

From your project root, run this command with Node.js 22.14+ and npm.

```sh
npx master-workflow@latest init
```

If npm asks to download [master-workflow](https://www.npmjs.com/package/master-workflow), confirm the package name. Review the target and proposed changes before approving the install. Start a fresh Codex session and use the [read-only check above](#quick-install).

The installer preserves existing project rules and adds no project dependencies. Append `--dry-run` to preview without writing. For an upgrade, `@latest` selects the installer tagged latest on npm.

```sh
npx master-workflow@latest status
npx master-workflow@latest doctor
npx master-workflow@latest update --dry-run
npx master-workflow@latest update
```

If the installer reports a conflict, check the file and line numbers it lists. [Review older installations and tracked mission files](docs/QUICKSTART.md#resolve-installation-conflicts) before retrying. Approval flags cannot bypass these checks.

To preview removal, run `npx master-workflow@latest remove --dry-run`. See [backup and recovery](docs/QUICKSTART.md#cli-recovery) before restoring files.

<details>
<summary>Install offline from a verified tarball</summary>

Place the verified tarball in the parent directory of your project. From the project root, use a POSIX shell or PowerShell.

```sh
npm exec --offline --yes --ignore-scripts --package="$PWD/../master-workflow-1.5.0.tgz" -- master-workflow init
```

The first `--yes` is for npm. The installer still asks before writing. Append `--yes` after `init` for an unattended install.

</details>

## Try it

[Fix a ticket counter with a failing regression first](docs/QUICKSTART.md#first-task) or [ask for a plan](docs/QUICKSTART.md#planning-and-steering). Check the inputs, diff, commands, results and anything left unverified. Larger tasks can use optional subagents and a local mission record. Model controls, delegation and native recovery depend on the client and permissions. Markdown cannot enforce tests or keep a session running.

Review how the solution fits the project separately from whether its tests pass. When [resuming work](docs/QUICKSTART.md#feature-and-resume-prompts), confirm which session owns the checkout and check pending jobs before retrying them.

[Quick start](docs/QUICKSTART.md) · [Python preview and update](docs/QUICKSTART.md#source-setup) · [Example files](examples/count-open) · [Troubleshooting](docs/QUICKSTART.md#troubleshooting)

[Changelog](docs/CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Maintainer guide](docs/MAINTAINERS.md) · [MIT license](LICENSE)

An independent community project by [Shane A. Michel](https://smws.us). No affiliation with or endorsement by OpenAI.
