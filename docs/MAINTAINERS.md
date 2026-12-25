# Maintaining MASTER Workflow Kit for Codex

The repository’s [AGENTS.md](../AGENTS.md) applies to kit maintenance. Read it, [MASTER](../templates/MASTER.md) and available local progress before work. Resume only the matching mission. Reconcile changes, activity and permissions before writing.

## Review a change

1. Copy the [research template](../research/TEMPLATE.md) into a private dated note. Record primary sources, date, client, version, scope, prior behavior and reproduction. Separate observations, recommendations and speculation. Keep unverified proposals private. This process needs no scheduled job.
2. Test the claim in an isolated project. Record the decision and limits. For client-specific changes use the [capability check](QUICKSTART.md#check-the-loader) separately. Keep private inputs and transcripts local.
3. Change reusable orchestration in [MASTER](../templates/MASTER.md) and the managed block in [the loader](../templates/AGENTS.addition.md). The packager adds the starter heading. Keep project rules outside both templates. Add regression coverage and have a second reviewer check the diff, fallback, limits, permissions, migration and evidence.

## Check and build

Run from the kit root with Python 3.10+ and its standard library. Start with the narrowest relevant test, then run all three commands.

```sh
python3 scripts/kit.py validate
python3 -m unittest discover -s tests -v
python3 scripts/kit.py package
```

Validation checks required inputs, release declarations, fenced JSON and the generated loader. Tests use disposable fixtures. Check counts and skips. Record live client results separately. Packaging writes an explicit file list to a versioned directory, ZIP and checksum under `dist/`. Different output at the same version stops the build. Never edit generated output. Use fresh checkouts when comparing candidates.

Review the installed instructions for behavior and engineering quality separately. For recovery changes, exercise a pending job, a lost response and a second session with uncertain ownership where supported. Record which observations came from a live client, a simulation or a static check. Keep the historical text in `tests/fixtures/master-1.4.2.txt` fixed to the published digest. It supplies offline upgrade inputs and stays outside both packages.

Preview only the intended disposable target. Follow the [source walkthrough](QUICKSTART.md#source-setup) and [recovery steps](QUICKSTART.md#troubleshooting). Inspect reads the root without building. Update previews the reviewed checkout and can display private instructions. Stop editors before apply. The updater appends a missing block when it detects no legacy cues and otherwise replaces only the marked block. Detection is heuristic. Review nested instructions, overrides, unknown files, customizations and both resulting files. Reopen the session. No installer step migrates missions. Only roll out to real projects with separate authorization.

## Cut a release

1. Check local and public tags and releases for an unused version. Update `release.json`, the MASTER header and JSON example, guide version, dates, sample commands, README links and newest [changelog](CHANGELOG.md) entry together. Change state schema only with an intentional migration plan.
2. Preserve all approved hashes in `baselines.sha256`. Run `shasum -a 256 templates/MASTER.md` at the old and new revisions. Record each approved digest once in lowercase on its own line. The first two baselines are 1.0 (verified by reversing and reapplying the original patch) and 1.1 (the original import). Keep historical archives private.
3. Review the staged paths, diff, author metadata and all outgoing commits. Use a verified GitHub no-reply identity. When maintaining a separate private source, fetch the public branch in a dedicated public clone. Reconcile public contributions first. Copy only individually reviewed public files there and inspect additions and deletions. Never push private ancestry, research notes, backups, local guides or mission state. Keep the public history linear across snapshots.
4. Commit the reviewed candidate. Run all checks in two independent clean checkouts. Compare ZIPs byte for byte, inspect each member against the source or generated starter, check the manifest and exercise both setup paths. Verify the automatically generated companion digest from inside `dist/`, substituting the new release number.

```sh
cd dist
zip="master-workflow-v1.5.0.zip"
shasum -a 256 -c "$zip.sha256"
```

5. With release authorization, push only the reviewed public branch with `--no-follow-tags`. Wait for passing CI on the exact commit before creating and pushing that single new tag. Keep publishing outside pull request CI. Attach the checked ZIP and checksum to a new release with install and upgrade notes. Download anonymously, compare the digest and repeat setup. Verify links, license, default branch, tag target and private reporting. Record both revisions when they differ. Never replace published assets or reuse a version.

The manifest covers every other payload file. Hashes detect differences only when compared with a trusted reference. Review action pins against upstream release commits before updating CI.

## Build and test the installer

Use Python 3.10+, Node 22.14+ on a supported [LTS line](https://nodejs.org/en/about/previous-releases), npm and Git for the tracking fixture. No dependency installation is required. Run the Python checks above and these commands at the kit root.

```sh
npm run build
npm test
npm pack --offline --dry-run
npm pack --offline
npm run test:pack
```

Set the npm version in `package.json` with each release. Review the canonical loader before appending its SHA-256 to `loader-baselines.sha256` when it changes. Keep both baseline lists oldest first, current digest last, with no duplicates. The build and prepack use `scripts/kit.py npm` to generate ignored `cli/assets.json`. Unexpected changes at the same version fail. Compare the tarball’s seven files against the allowlist. It must contain the binary, two modules, generated assets, license, README and package metadata only. Never include private records, maintenance instructions, tests or developer scripts. The smoke test compares the tarball to source and ZIP and uses an empty npm cache and disposable project offline. Check Linux, macOS and Windows CI results. The manual setup tests simulate local setup. Record a live fresh-session loader check separately.

For a standalone trial in a POSIX shell, run from the kit root after packing.

```sh
tarball="$PWD/master-workflow-1.5.0.tgz"
target="$(mktemp -d)" && cd "$target" &&
npm exec --offline --yes --ignore-scripts --package="$tarball" -- master-workflow init --yes &&
npm exec --offline --yes --ignore-scripts --package="$tarball" -- master-workflow status &&
npm exec --offline --yes --ignore-scripts --package="$tarball" -- master-workflow doctor &&
npm exec --offline --yes --ignore-scripts --package="$tarball" -- master-workflow update --yes &&
npm exec --offline --yes --ignore-scripts --package="$tarball" -- master-workflow remove --yes
```

## npm release

Publish [master-workflow](https://www.npmjs.com/package/master-workflow) manually with release authorization. Check the registry, publisher, access and package history. Verify that the proposed version is unused and the README in the tarball matches the approved GitHub source, including the live install command.

```sh
npm config get registry
npm whoami
npm view master-workflow name maintainers repository dist-tags versions --json
npm owner ls master-workflow
```

Stop if ownership or project identity is uncertain. After CI passes and the GitHub release is verified, publish the same reviewed tarball used for the dry run. If npm reports that publication is processing, wait for the expected version and verify the registry before retrying.

```sh
npm publish --dry-run ./master-workflow-1.5.0.tgz --access public --tag latest
npm publish ./master-workflow-1.5.0.tgz --access public --tag latest
npm view master-workflow@latest version dist.integrity repository maintainers --json
npm owner ls master-workflow
```

Download with `npm pack master-workflow@1.5.0 --ignore-scripts` in a new empty temporary directory. Compare the tarball byte for byte with the local one, verify the latest tag and publisher and repeat the disposable lifecycle. Verify the live commands below in a disposable project with a fresh npm cache. Compare the README on the public npm page with GitHub and recheck the public ZIP prompt in a fresh session.

```sh
npx master-workflow@latest init
npx master-workflow@latest update
```

[The npm exec resolver](https://docs.npmjs.com/cli/v11/commands/npm-exec/) uses the requested package specifier. `@latest` asks for the version selected by the publisher’s latest distribution tag. The CLI installs the assets inside that version. Review changes before applying them.
