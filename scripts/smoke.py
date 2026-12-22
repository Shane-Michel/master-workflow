"""Compare an actual npm pack tarball against source and ZIP, then exercise it offline."""
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import zipfile

import kit


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def verify(root, tarball, version, files):
    expected = {"package.json", "LICENSE", "README.md", "cli/main.mjs", "cli/project.mjs",
                "cli/storage.mjs", "cli/assets.json"}
    with tarfile.open(tarball) as package:
        check(sorted(package.getnames()) == sorted("package/" + name for name in expected),
              "Unexpected tarball contents")
        for name in expected:
            item = package.getmember("package/" + name)
            check(item.isfile() and package.extractfile(item).read() == (root / name).read_bytes(), name)
            if name == "cli/main.mjs" and sys.platform != "win32":
                check(item.mode & 0o111, "Missing executable permission")
    assets = json.loads((root / "cli/assets.json").read_bytes())
    check(assets["version"] == version, "Wrong npm version")
    for key, name in (("masters", "baselines.sha256"), ("loaders", "loader-baselines.sha256")):
        check(assets[key] == (root / name).read_text().splitlines(), name)
    with zipfile.ZipFile(root / "dist" / f"master-workflow-v{version}.zip") as archive:
        for name in ("AGENTS.md", "AGENTS.addition.md", "MASTER.md", "LICENSE"):
            check(archive.read(name) == files[name] == assets["files"][name].encode(), name)
    print("Verified seven package files, executable, baselines, ZIP agreement and license.")


def main(node, npm):
    root = kit.ROOT
    version, files = kit.release(root)
    kit.package(root, version, files)
    name = json.loads((root / "package.json").read_bytes())["name"]
    tarball = root / f"{name.lstrip('@').replace('/', '-')}-{version}.tgz"
    verify(root, tarball, version, files)
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp).resolve()
        check(not work.is_relative_to(root), "Use a temp directory outside the checkout")
        project = work / "clean café"
        project.mkdir()

        def run(*args):
            command = [node, npm, "exec", "--offline", "--yes", "--ignore-scripts",
                       "--cache=" + str(work / "cache"), "--package=" + str(tarball),
                       "--", "master-workflow", *args]
            return subprocess.check_output(command, cwd=project).decode()

        check(run("--version").strip() == version, "Wrong executable")
        run("init", "--dry-run")
        check(not list(project.iterdir()), "Unexpected preview changes")
        run("init", "--yes")
        notice = project / "licenses/MASTER-Workflow-Kit.txt"
        check(notice.read_bytes() == files["LICENSE"], "Wrong installed license")
        for key in ("AGENTS.md", "MASTER.md"):
            check((project / key).read_bytes() == files[key], key)
        for cmd in ("status", "doctor"):
            check("current" in run(cmd), cmd)
        check("Already current" in run("update", "--yes"), "Unexpected update")
        run("remove", "--yes")
        check(not any((project / name).exists() for name in ("MASTER.md", "AGENTS.md",
              "package.json", "package-lock.json", "node_modules")) and not notice.exists(), "Removal")
        print("Offline packed lifecycle passed.")


if __name__ == "__main__":
    main(*sys.argv[1:])
