# MASTER Workflow Kit for Codex

Version: 1.5.0 | Updated: 2026-12-25 | State schema: 2

Use **manual setup** for the ZIP, **terminal setup** for the standalone installer or **source setup** for the Python updater. Try a disposable folder first. Shell examples use a POSIX shell.

## Manual setup

1. Use **master-workflow-v1.5.0.zip** and its **.zip.sha256** from the same stable [release](https://github.com/Shane-Michel/master-workflow/releases), or use a trusted local build. Never use GitHub’s source archives or the maintenance `AGENTS.md`. Work in a new private temporary directory outside the project. Require a single digest naming that exact basename. Compare the digest to `shasum -a 256 master-workflow-v1.5.0.zip` or `sha256sum master-workflow-v1.5.0.zip` before extraction.
2. Inspect the verified archive. Require exactly the seven unique regular top-level files listed under **Bundle and limits**. Reject links, unexpected paths, duplicate names and unreasonable sizes. Extract those same verified bytes into a fresh empty directory. Check the manifest version against the tag and all six file digests. The remaining steps work offline.
3. Stop other writers. Confirm the project root and inspect every intended path and parent. Stop **before writing** for links, unexpected types, pending updates, unsafe conflicts or uncertainty. Identify the active instructions. A nonempty root `AGENTS.override.md` wins over `AGENTS.md`. Check nested instructions and never write inactive rules. Review existing MASTER, marked blocks and notices against trusted releases. Stop for customized or unknown content, duplicate, hidden, reversed or incomplete markers, old unmarked workflow sections or a downgrade. Reconcile differences manually first.
4. Check for already tracked private files, including in linked worktrees. Stop if found. Never automatically untrack them. Back up all affected files privately outside the project. Recheck for changes before each write. Preserve local rules and line endings. Add missing `.master/` and `.master-workflow-*/` patterns to project ignore rules or local Git excludes, even before creating private records. Verify exclusions in Git. Keep the project’s own license.
5. Copy `MASTER.md` to the project root and `LICENSE` to `licenses/MASTER-Workflow-Kit.txt`, creating the directory if needed. Keep this notice with distributed copies. Leave identical files alone.
6. **New setup** with no existing root rules uses the ZIP’s generated `AGENTS.md`. For **existing rules**, merge `AGENTS.addition.md` once into the effective file, replacing only a verified older block inclusive of these lines. Keep the addition file in the bundle.

```text
<!-- BEGIN MASTER WORKFLOW -->
<!-- END MASTER WORKFLOW -->
```

For example, your sample folder can start empty.

```text
Before                         After
ticket-demo/                   ticket-demo/
                               ├── .gitignore
                               ├── AGENTS.md
                               ├── MASTER.md
                               └── licenses/
                                   └── MASTER-Workflow-Kit.txt
```

Check the diff, including new files, before starting Codex. From the project root to your working directory, Codex selects at most one instruction file per directory. A nonempty `AGENTS.override.md` takes priority there. Closer instructions can change how root rules apply. Inspect each relevant scope, reconcile conflicts with the project owner and ensure one effective loader. The loader tells Codex to read `MASTER.md`. Adding a fallback filename alone won’t load two files at the same level.

Compare installed files to the bundle and backups, check the notice and exclusions, and report the version, changed paths and backup location. On failure, compare and restore only your changes, preserving newer edits.

## Terminal setup

Use Node.js 22.14 or later on a supported LTS line and npm. From the project root, run the [published installer](https://www.npmjs.com/package/master-workflow).

```sh
npx master-workflow@latest init
```

If npm asks to download the package, confirm the name. Review the installer’s preview before approving changes. For offline use, place a verified local tarball one directory above the project and run the following command instead.

```sh
npm exec --offline --yes --ignore-scripts --package="$PWD/../master-workflow-1.5.0.tgz" -- master-workflow init
```

npm uses its cache and runs the bundled binary. The CLI needs no downloads, Git executable, Python, global installation or changes to application dependencies. In the offline command, the first `--yes` applies to npm. The installer still asks before writing.

Replace `init` at the end with another command. An optional directory after the command selects that exact target. Default is the current directory. Check the printed path. Stop writers and inspect the preview. The CLI asks once in a terminal. Use `--dry-run` to preview or append `--yes` to approve writes without a terminal. Neither bypasses checks.

| Command | Action |
| --- | --- |
| `init` | Install or fill missing files. Repeating a current install changes nothing. |
| `status` | Read the root state and installed and bundled versions. |
| `doctor` | Diagnose conflicts, exclusions and missing files. Count nested instructions for manual review. |
| `update` | Preview with `--dry-run` using the newer installer, then apply to a recognized installation. |
| `remove` | Preview first. Remove only verified CLI additions. Review uncertain or preexisting content manually. |
| `--help`, `--version` | Show usage or bundled version. |

Exit 0 means success, including a preview or informational status. Exit 1 means unsafe input, a failed operation or a noncurrent doctor result. Exit 2 means invalid usage or a declined write. After changes start a fresh session and [check the loader](#check-the-loader).

The installer keeps `.master-workflow-state/ownership.json` and private backups locally. Without ownership evidence use manual removal below. Exclusions, mission history, backups, unrelated notices and possibly empty directories stay in place. The CLI checks project `.gitignore` even with local excludes. It inspects standard Git indexes (versions 2 and 3 with SHA-1, including linked worktrees). For unsupported formats, split or sparse indexes or unusual Git layouts, check tracking manually and use manual setup. The root check cannot prove activation or evaluate nested policy.

### Resolve installation conflicts

Run `npx master-workflow@latest status` from the target root. On a first install, missing kit files are expected. Preview with `init --dry-run`. A recognized older kit needs `update --dry-run` instead. A cancelled prompt leaves the project unchanged.

**References in local rules.** A conflict such as `AGENTS.md:52` points to the first line of a possible reference. The installer shows up to 12 locations without printing your instructions. Check the named file, including any active override. A recognized block can still have conflicting rules elsewhere in the file.

1. Stop writers. Make a private backup outside the project of the instructions, workflow, ignore rules and mission records, including ignored files.
2. Compare the marked block and workflow with a trusted release. Preserve project safeguards and keep one complete managed block. For example, if the block already supplies the same instruction, you can change “Follow MASTER.md for planning” outside it to “Follow the managed workflow for planning”. Review actual custom rules individually. Avoid blanket substitutions. Keep meaningful paths intact and use manual review when the automated check cannot resolve them.
3. Repeat `status`. An older version header alone does not establish that the file is safe to replace. For a recognized upgrade run `npx master-workflow@latest update --dry-run`, review the target and changes, then repeat without `--dry-run`. Run `doctor`, check your project rules and start a fresh session. Leave existing schema 2 missions in place.

**Tracked private state.** Ignore rules cannot untrack files already in Git. Inspect locally with `git ls-files -- .master '.master-workflow-*'`. Protect each affected clone with a verified private backup before changing tracking. Review the index and history separately with the project owner. Removing tracked paths in a commit can delete other clones’ copies when they pull. Earlier commits still contain the records. The installer never untracks files or rewrites history.

### CLI recovery

Each write stages replacements under `.master-workflow-pending/`. Ordinary failures attempt rollback and retain a private backup. If interrupted, stop writers and inspect this folder privately. For a CLI journal (`format` is `master-workflow-cli-1`), do **not** use Python recovery. Keep backups excluded from Git even after a failed install.

1. Save a separate private copy of the pending directory and affected files. Check each `files` entry against the intended paths. A null hash means absent. Verify each original identified by `copy` against its SHA-256 `before` value.
2. Leave files matching `before` alone. Only if the current hash matches `after`, restore the verified original and mode, or move a newly created file aside. Preserve any newer work. Manually reconcile missing journals, changed files or invalid backups.
3. Once verified, move the pending directory to a private backup outside the project. Run `doctor` and preview again. Use the same comparisons for a completed operation’s printed backup.

## Source setup

Use Git and Python 3.10 or later. The tool uses only the standard library. From a reviewed local checkout, start at `python3 --version` below. For a published tag, start from the top in a directory where you can create a new checkout. Cloning writes the kit and `mktemp` creates a separate empty target in your system temporary directory. Keep the same shell open. Stop if any command fails.

```sh
target="" &&
git clone --branch v1.5.0 --depth 1 "https://github.com/Shane-Michel/master-workflow.git" "master-workflow-kit" &&
cd "master-workflow-kit" &&
python3 --version &&
target="$(mktemp -d)" &&
printf '%s\n' "$target" &&
python3 scripts/kit.py inspect "$target" &&
python3 scripts/kit.py update "$target"
```

Inspect reads root files and reports known baselines. Update without `--apply` prints a local preview and leaves the target untouched. Expect a missing MASTER and proposals for two files. Check the target path, each change, any warnings and the source tag. Keep diffs private. Stop if anything looks wrong.

Stop concurrent writers. Check tracked state and exclude private directories as in manual setup before applying. Apply writes the two instruction files as needed and a private backup. The next two commands create the notice directory and copy the MIT text separately. The final commands only read.

```sh
test -n "$target" &&
python3 scripts/kit.py update "$target" --apply &&
mkdir -p "$target/licenses" &&
cp -i "LICENSE" "$target/licenses/MASTER-Workflow-Kit.txt" &&
python3 scripts/kit.py inspect "$target" &&
python3 scripts/kit.py update "$target"
```

Expect `recognized baseline`, a managed loader and then `Already current`. The updater only checks the root. Review nested instructions as in manual setup. For the rest of this guide open the printed target folder in Codex and run `cd "$target"` in your shell.

## Check the loader

Keep `.master/` and `.master-workflow-*/` out of Git and shared archives. Add those patterns to local Git excludes or your project ignore rules before starting work. They can contain private mission history, diffs, paths, journals and backups. Keep them available locally for recovery. Never store credentials in them.

Open a fresh Codex session in the target and send this prompt.

```text
Read only. Before opening additional files, identify the project instructions
already in effect and what they ask you to load. Then read the applicable
instructions and root MASTER.md. Report its version, the active scope, and
one verification rule. Report the active mode, available subagent, model,
effort and resume controls, and any locked settings.
If supported, ask one read-only scout to list likely test commands and collect
its answer. Otherwise inspect directly. Do not edit, create mission state,
change settings or run project scripts. Mark unconfirmed capabilities unknown.
```

Look for the loader, version 1.5.0, and a rule such as checking which tests actually ran. An empty folder may have no test commands. A scout start alone does not establish a result. Separate confirmed controls from requests. Reading a named file on demand does not prove automatic discovery. If the loader was missing, follow troubleshooting below.

For an authorized CLI run that needs a different reasoning effort, check `codex exec --help` or `codex review --help` and the selected model's supported levels. Use `--effort` only when available and permitted. Keep locked settings. Record a requested value separately from any confirmation the runtime provides.

## First task

In the installed **disposable** project, create these three files. In a source checkout the same samples live in `examples/count-open/`. Use an empty target because these commands write files.

```sh
cat > tickets.txt <<'EOF'
open Fix sort order
closed Update help
open Add export
EOF
cat > count.sh <<'EOF'
#!/bin/sh
awk '$1 == "open" { count++ } END { print count + 0 }' "$1"
EOF
cat > test.sh <<'EOF'
#!/bin/sh
set -eu
actual=$(sh count.sh tickets.txt)
test "$actual" = 2
printf '%s\n' 'PASS: 2 open tickets'
EOF
sh test.sh
printf 'OPEN Fix sort order\n' | sh count.sh -
```

Expected baseline output is `PASS: 2 open tickets` followed by `0`. That zero reproduces the bug. Now send this prompt to Codex.

```text
Read the project instructions and MASTER.md. Fix count.sh so the first field
matches open regardless of case. Add a failing regression to test.sh first.
Preserve the original check and input. Run both checks after the fix.
Work locally without delegation. Report the diff, commands, exit results and
anything skipped. Do not commit or publish.
```

Run `sh test.sh` yourself and repeat the final pipeline above. After a successful fix expect exit zero and a count of `1` for the uppercase input. Check that the added test really exercises uppercase and would fail on the old script. Review the file contents and command transcript. In Git, use `git status --short`, `git diff` and `git diff --cached` and open untracked files separately. A proposed command or zero discovered tests provides no evidence of the fix.

Try `printf 'closed open\nOpEn Bug\n' | sh count.sh -`. Expect `1` because only the first field counts. A whole-line search could pass the original tests and still count both lines. Check that the original data and assertions survived. Separately review whether the fix follows the existing shell conventions and avoids unnecessary dependencies. With delegation disabled, identify this as self-review.

## Planning and steering

For the next feature, try this prompt in an ordinary chat or use `/plan` if available.

```text
Plan only. How would you add an optional status argument to count.sh
while preserving its default behavior? Include tests and stop before edits.
```

Expect a plan and no project changes, including under `.master/`. To proceed, leave Plan mode if necessary and request implementation with the feature prompt below. In a new chat, include the accepted plan and any corrections. A direct implementation request can proceed without this planning step.

Use the mode your client shows. On some models `/goal` and `/persistent` both select Persistent mode, which fixes reasoning effort and may use more tokens. Elsewhere `/goal` can start Goal mode with a separate progress control. Use only one. Ordinary chat and file-based resume work without either. No mode grants extra permissions, changes the mission limits or requires a TOML file.

## Feature and resume prompts

For a larger change, try this in the same sample.

```text
Follow MASTER.md. Add an optional status argument to count.sh, defaulting
to open. Verify closed returns 1 and the previous cases still pass. If native
subagents are available, delegate a read-only edge-case review and verify
the result yourself. Otherwise work sequentially. Keep changes local.
Record the tested inputs, results and next step under .master/.
```

While work runs, ask for a status update or add a correction such as “Also match the status argument without regard to case.” Expect work to continue after a status update. For the correction, look for a new `CLOSED` case returning `1` and fresh results for affected checks. A pause should stop work until you request continuation.

After interruption, select the matching chat if available or open the same project in a new session. Identify the mission by its objective and ID. Switching sessions can leave the previous turn running. If ownership is unclear, inspect read-only until the previous master stops or hands off, including before updating checkpoints.

```text
Read the current project instructions and MASTER.md. Find the matching ticket
counter mission under .master/missions/. Stop if the match is ambiguous.
Check state.json, its previous checkpoint, evidence and handoff against the
files, branch, environment, latest corrections, permissions and live activity.
Recheck mode, goal, model, provider, effort and available controls.
Preserve mission IDs, counters, deadline and scope. Recheck stale evidence.
Follow any pending job by its original handle. Never repeat an operation
with unknown effects. Only after confirming ownership, save the reconciled
checkpoint and continue the next safe step.
```

Native resume depends on the client. A worker ID or process handle may differ from a session ID. Check the original process has stopped before starting another. Mission files help reconstruct progress. They cannot restart workers or restore lost source files.

For example, if a build service accepted a job before a disconnect, look up that job through the original service. Wait within limits or continue independent work. Verify the returned artifact against the intended inputs. If the job cannot be located, record the uncertainty and hold any retry that could duplicate it. Keep private links and tokens out of mission records.

## Updates and removal

Review a newer release and its changelog in a separate folder. Back up your current files. For a manual upgrade repeat the merge above. For a source upgrade clone the new reviewed tag, enter that checkout, set `target` to the intended absolute project path, and repeat inspect, preview, review, apply and recheck. Compare the notice too. A known older MASTER can be replaced. Preserve customized edits manually. Leave existing missions in place. This release keeps schema 2.

**Rollback after a completed update** is manual. Find the printed `.master-workflow-backup-…` directory. Compare the saved originals and journal with the current files. Only changed files appear. A null original hash means that file was absent. Restore just the intended content, merging any newer edits. For a manual install use your own backup.

**Safe removal** starts by stopping active work. Remove only the marked block from the active instructions. Retire a starter or root MASTER only after confirming it is kit-only and unused. Keep unrelated instructions, mission history and notices for any retained copies. Check the diff and reopen the session.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| Loader ignored or rules conflict | Check the working directory, root, spelling, overrides, nested scopes and instruction size limit. Resolve conflicts, reopen and repeat the check. Explicitly request a read of both files if necessary. |
| No agents or model controls | Work sequentially. Leave unconfirmed settings unknown. A prompt cannot enable unavailable controls. |
| Duplicate, broken or legacy blocks | Back up the file. Check fences and comments. Consolidate the workflow into one complete pair of markers while preserving custom rules. Preview again. |
| Unknown baseline or root override | Compare with a trusted release. Manually merge custom files and the effective override. Never add a local edit to the approved hashes. |
| Pending update | Stop all writers and follow interruption recovery below. Do not discard the directory. |

**Interruption recovery** is only for an unfinished source update. Individual file replacements can be interrupted. Ordinary errors attempt rollback. Inspect `.master-workflow-pending/`, its journal and originals privately and confirm the target belongs to this update. From the trusted kit checkout with the correct `target` set, run the following commands.

```sh
test -n "$target" &&
python3 scripts/kit.py recover "$target" --apply &&
python3 scripts/kit.py update "$target"
```

Recovery writes restored originals, moves newly installed files aside and renames the pending directory. Without a journal it treats preparation as unstarted. Unexpected changes or corrupt backups need manual comparison. Preview before retrying. There is no filesystem lock or power-loss guarantee.

## Bundle and limits

The ZIP includes `MASTER.md`, starter `AGENTS.md`, merge source `AGENTS.addition.md`, `LICENSE`, `QUICKSTART.md`, `CHANGELOG.md` and `manifest.json`. The manifest lists the release, schema and SHA-256 of each other file. Compare against a trusted source. A checksum alone cannot establish origin.

The default workflow tracks up to three open workers, one delegation level, 32 starts, 96 task attempts, three attempts per task and 72 elapsed hours per mission. Runtime limits may be lower. These instructions cannot enforce quotas, guarantee parallel work or keep a process running.

Optional online references from OpenAI cover [instruction discovery](https://learn.chatgpt.com/docs/agent-configuration/agents-md), [subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents), [long-running work](https://learn.chatgpt.com/docs/long-running-work) and [non-interactive sessions](https://learn.chatgpt.com/docs/non-interactive-mode).
