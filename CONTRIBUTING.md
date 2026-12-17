# Contributing

For a bug, include the kit version, OS, client, Python version if relevant, sanitized inputs, exact commands, expected result and what happened. For a feature, describe the task and a way to verify the improvement. Use [private reporting](SECURITY.md) for security issues.

1. Make a focused change from `main`. Keep workflow changes in the templates, with a regression case and matching docs. Include primary references for client behavior. Keep generated files, missions, raw logs and project-specific instructions out of the diff.
2. Use only disposable projects for installation tests. Run these in the repository root with Python 3.10 or later.

```sh
python3 scripts/kit.py validate
python3 -m unittest discover -s tests -v
python3 scripts/kit.py package
```

3. Open a pull request with the observed results, any skips, compatibility risks and sanitized reproduction. Identify live client checks separately. Only contribute work you can license under the [MIT license](LICENSE) and preserve applicable notices.

Maintainers review the diff, test selection, privacy and impact on existing projects. CI checks source and packaging. Maintainers handle release metadata, approved hashes, independent rebuilds, tags and assets through the [release process](docs/MAINTAINERS.md#cut-a-release).
