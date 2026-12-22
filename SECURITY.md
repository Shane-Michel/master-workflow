# Security policy

Use GitHub’s [private vulnerability report form](https://github.com/Shane-Michel/master-workflow/security/advisories/new) while signed in. You can also open the repository’s Security tab and choose **Report a vulnerability**. Keep vulnerability details out of public issues and pull requests.

Include the affected release or commit, environment, impact and a minimal reproduction in a disposable project. Replace real names, paths and data with invented values. Omit credentials, raw transcripts, mission directories and backups.

The maintainer reviews reports privately, checks the affected versions and coordinates a fix and disclosure with the reporter. Please keep details private until coordinated disclosure. Check the latest release for fixes and review changes before installing them.

## Installer boundaries

Use a trusted stable release and its exact checksum sidecar, or a reviewed local build. A matching digest detects corruption. It cannot authenticate a compromised publisher. Verify npm ownership, the package name and the tarball before executing it. The installer runs locally without telemetry, install hooks, credential access or CLI downloads. npm itself can access the registry unless run offline. Use a trusted project and npm configuration.

Stop writers, automatic staging and sync before installing. The CLI checks regular files, parent directories, Git tracking and content before replacement. It uses an exclusive pending directory and private originals. Individual renames cannot guarantee a multi-file transaction or defend against a hostile concurrent filesystem, power loss or altered ownership metadata. Protect backups with local access controls, especially on Windows. Check Git exclusions independently and keep private records out of shared archives. Never trust a journal from an unknown source. See [recovery](docs/QUICKSTART.md#cli-recovery) before retrying.
