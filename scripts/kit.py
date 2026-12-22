"""Offline MASTER Workflow Kit commands."""
import argparse
import difflib
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import tempfile
import unicodedata
import uuid
import zipfile

ROOT = Path(__file__).resolve().parents[1]
MASTER, AGENTS, OVERRIDE = "MASTER.md", "AGENTS.md", "AGENTS.override.md"
SOURCES = {
    "LICENSE": "LICENSE",
    MASTER: "templates/MASTER.md",
    "AGENTS.addition.md": "templates/AGENTS.addition.md",
    "QUICKSTART.md": "docs/QUICKSTART.md",
    "CHANGELOG.md": "docs/CHANGELOG.md",
}
PENDING = ".master-workflow-pending"


def digest(data):
    return None if data is None else hashlib.sha256(data).hexdigest()


def read(path):
    try:
        mode = path.lstat().st_mode
    except FileNotFoundError:
        return None
    if not stat.S_ISREG(mode):
        raise ValueError(f"Expected regular file at {path}, refusing links")
    return path.read_bytes()


def locations(text, matches):
    """Bound diagnostic output and never quote local instructions."""
    result = []
    line, offset = 1, 0
    for match in matches:
        line += text.count("\n", offset, match.start())
        offset = match.start()
        location = f"{AGENTS}:{line}"
        if result and result[-1] == location:
            continue
        if len(result) == 12:
            result.append("more matches omitted")
            break
        result.append(location)
    return ", ".join(result)


def block(text):
    # Only complete marker lines are safe replacement boundaries.
    hits = list(re.finditer(r"(?i)\b(?:begin|end)[\s_-]+master[\s_-]+workflow", text))
    if not hits:
        comments = locations(text, re.finditer(r"(?i)<!--[^>]*master[^>]*workflow", text))
        if comments:
            raise ValueError(f"Ambiguous workflow comment at {comments}. Review manually.")
        return None
    matches = list(re.finditer(
        r"(?m)^ {0,3}<!-- (BEGIN|END) MASTER WORKFLOW -->[ \t]*(?=\r?$)", text))
    if len(hits) != 2 or [m[1] for m in matches] != ["BEGIN", "END"]:
        raise ValueError(f"Malformed, duplicate or reversed workflow markers at {locations(text, hits)}. "
                         "Back up the file and reconcile one complete BEGIN/END pair.")
    reject_unclosed_context(text[:matches[0].start()])
    reject_unclosed_context(text[:matches[1].start()])
    return matches[0].start(), matches[1].end()


def reject_unclosed_context(text):
    fence = None
    for line in text.splitlines():
        token = re.match(r"^\s*(`{3,}|~{3,})", line)
        if token and fence is None:
            fence = token[1]
        elif fence and re.fullmatch(r"\s*" + fence[0] + "{" + str(len(fence)) + r",}\s*", line):
            fence = None
    if fence or text.rfind("<!--") > text.rfind("-->"):
        raise ValueError("Ambiguous Markdown fence or comment around loader. Review manually.")


def release(root):
    required = [*SOURCES.values(), "release.json", "README.md", "AGENTS.md"]
    missing = [name for name in required if not (read(root / name) or b"").strip()]
    if missing:
        raise ValueError("Missing or empty approved inputs: " + ", ".join(missing))
    meta = json.loads((root / "release.json").read_text(encoding="utf8"))
    if not isinstance(meta, dict):
        raise ValueError("Expected release.json object")
    version, schema = meta.get("version"), meta.get("state_schema")
    if not isinstance(version, str) or not re.fullmatch(r"\d+\.\d+(?:\.\d+)?", version):
        raise ValueError("release.json needs numeric version string like 1.2")
    if type(schema) is not int or schema < 1:
        raise ValueError("release.json needs positive integer state_schema")
    files = {name: (root / src).read_bytes() for name, src in SOURCES.items()}
    for name, data in files.items():
        text = data.decode()
        for fence in re.finditer(r"(?im)^\s*(`{3,}|~{3,})json[ \t]*\r?\n", text):
            body = text[fence.end():]
            end = re.search(r"(?m)^[ \t]*" + fence[1] + r"[ \t]*\r?$", body)
            if not end:
                raise ValueError(f"{name}: unclosed JSON fence")
            try:
                example = json.loads(body[:end.start()], parse_constant=reject_constant)
                if isinstance(example, dict):
                    if example.get("instructions_version", version) != version or example.get("schema_version", schema) != schema:
                        raise ValueError("example disagrees with release metadata")
            except ValueError as exc:
                raise ValueError(f"{name}: invalid JSON example: {exc}") from exc
        current = text
        if name == "CHANGELOG.md":
            current = re.split(r"(?m)^## ", text, maxsplit=2)[1:2]
            if not current or not re.match(r"v?" + re.escape(version) + r"(?![\d.])", current[0]):
                raise ValueError(f"First CHANGELOG.md release must be ## {version}")
            current = current[0]
        for label, pattern, expected in [
            ("version", r"(?i)\b(?:workflow(?: kit)?|master(?:\.md)?|version|release)[ -]*(?:version\s*)?[:= ]*v?(\d+\.\d+(?:\.\d+)?)", version),
            ("schema", r'(?i)\b(?:state[ _-])?schema(?:[ _-]version)?[" :_=v-]+(\d+)', str(schema)),
        ]:
            refs = re.findall(pattern, current)
            if name == MASTER and not refs:
                raise ValueError(f"MASTER.md: missing {label} declaration")
            if any(ref != expected for ref in refs):
                raise ValueError(f"{name}: inconsistent {label}, expected {expected}, found {refs}")
    loader = files["AGENTS.addition.md"].decode()
    span = block(loader)
    if not span or loader.strip() != loader[slice(*span)].strip():
        raise ValueError("AGENTS.addition.md must contain exactly one managed block")
    if not re.search(r"(?i)\bread\s+`?MASTER\.md`?[^.]*\broot\b", loader):
        raise ValueError("Loader must explicitly read MASTER.md in the project root")
    files[AGENTS] = b"# Project agent instructions\n\n" + files["AGENTS.addition.md"]
    starter = files[AGENTS].decode()
    if starter[slice(*block(starter))] != loader[slice(*span)]:
        raise ValueError("Starter loader differs from canonical block")
    manifest = {"version": version, "state_schema": schema,
                "sha256": {k: digest(v) for k, v in files.items()}}
    files["manifest.json"] = (json.dumps(manifest, sort_keys=True, indent=2) + "\n").encode()
    return version, files


def reject_constant(value):
    raise ValueError(f"Invalid JSON constant {value}")


def package(root, version, files):
    dist = root / "dist"
    if dist.is_symlink():
        raise ValueError("Refusing linked dist")
    dist.mkdir(exist_ok=True)
    directory = dist / f"master-workflow-v{version}"
    archive = dist / (directory.name + ".zip")
    checksum = dist / (archive.name + ".sha256")
    with tempfile.TemporaryDirectory(dir=dist) as temp:
        stage = Path(temp) / directory.name
        stage.mkdir()
        output = Path(temp) / archive.name
        with zipfile.ZipFile(output, "w") as z:
            for name, data in sorted(files.items()):
                (stage / name).write_bytes(data)
                info = zipfile.ZipInfo(name)
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                z.writestr(info, data)
        if directory.is_symlink() or (directory.exists() and
                ({p.name for p in directory.iterdir()} != set(files) or
                 any(read(directory / k) != v for k, v in files.items()))):
            raise ValueError(f"Different output at {directory}. Review release version.")
        if read(archive) not in (None, output.read_bytes()):
            raise ValueError(f"Different archive at {archive}. Review release version.")
        sidecar = f"{digest(output.read_bytes())}  {archive.name}\n".encode()
        if read(checksum) not in (None, sidecar):
            raise ValueError(f"Different checksum at {checksum}. Review release version.")
        if not directory.exists():
            stage.rename(directory)
        if not archive.exists():
            output.rename(archive)
        if not checksum.exists():
            (Path(temp) / checksum.name).write_bytes(sidecar)
            (Path(temp) / checksum.name).rename(checksum)
    print(directory, archive, checksum, sep="\n")


def npm_assets(root, version, files):
    meta = json.loads(read(root / "package.json"))
    if meta["version"] != version or meta["bin"] != {"master-workflow": "cli/main.mjs"}:
        raise ValueError("npm version or binary disagrees with the kit")

    def approved(path, name):
        hashes = (read(root / path) or b"").decode().splitlines()
        if (not hashes or len(set(hashes)) != len(hashes) or
                any(not re.fullmatch("[0-9a-f]{64}", h) for h in hashes) or
                hashes[-1] != digest(files[name])):
            raise ValueError(f"Review {name} against {path} before building")
        return hashes

    assets = {
        "version": version,
        "masters": approved("baselines.sha256", MASTER),
        "loaders": approved("loader-baselines.sha256", "AGENTS.addition.md"),
        "files": {key: files[key].decode() for key in (MASTER, AGENTS, "AGENTS.addition.md", "LICENSE")},
    }
    output = root / "cli/assets.json"
    data = (json.dumps(assets, ensure_ascii=False, indent=2) + "\n").encode()
    previous = read(output)
    if previous == data:
        return
    if previous is not None and json.loads(previous).get("version") == version:
        raise ValueError("Different npm assets at this version. Inspect and rebuild in a clean checkout.")
    replace(output, data, output.parent)


def inspect_target(target, known, files=None):
    before = {name: read(target / name) for name in (MASTER, AGENTS, OVERRIDE)}
    master = before[MASTER]
    status = ("missing" if master is None else "current" if files and master == files[MASTER]
              else "recognized baseline" if digest(master) in known else "customized or unknown")
    override = bool((before[OVERRIDE] or b"").strip())
    print(f"Target {target}\nMASTER.md: {status}")
    print("AGENTS.override.md: present, may supersede AGENTS.md here" if override
          else "AGENTS.override.md: absent or empty")
    old = (before[AGENTS] or b"").decode()
    span = block(old)
    outside = old
    if span:
        start, end = span
        outside = old[:start] + "\n" * old.count("\n", start, end) + old[end:]
    outside = "".join(c for c in unicodedata.normalize("NFKC", outside) if unicodedata.category(c) != "Cf")
    cues = (r"(?i)autonomous\s+mission\s+workflow|master[\s._-]*(?:workflow|md|orchestrat\w*|mission)"
            r"|\.master/|(?:begin|end)[\W_]*master|<!--[^>]*(?:begin|end|master)[^>]*workflow")
    legacy = locations(outside, re.finditer(cues, outside))
    print("Managed loader:", bool(span), "Possible legacy section:", bool(legacy))
    if legacy:
        print("Possible legacy workflow outside markers at", legacy)
        print("Back up first. Preserve local rules and reconcile manually before previewing again.")
    return before, status, override, old, span, legacy


def plan(target, files, known):
    before, status, override, old, span, legacy = inspect_target(target, known, files)
    loader = files["AGENTS.addition.md" if before[AGENTS] is not None else AGENTS].decode()
    newline = "\r\n" if "\r\n" in old else "\n"
    if old:
        loader = loader.replace("\r\n", "\n").replace("\n", newline)
    if not span:
        reject_unclosed_context(old)
    if span:
        merged = old[:span[0]] + loader.rstrip("\r\n") + old[span[1]:]
    else:
        merged = old + (newline if old and not old.endswith("\n") else "") + loader
    changes = {MASTER: files[MASTER], AGENTS: merged.encode()}
    changes = {k: v for k, v in changes.items() if before[k] != v}
    if legacy:
        raise ValueError("Resolve the reported references before updating.")
    for name, content in changes.items():
        print("Proposed", name, digest(before[name]), "->", digest(content))
        for line in difflib.unified_diff((before[name] or b"").decode().splitlines(),
                                         content.decode().splitlines(), name, name, lineterm=""):
            print(line)
    if override or status == "customized or unknown":
        raise ValueError("Manual review required. No changes. Reconcile legacy rules, override or unknown MASTER.md first.")
    if not changes:
        print("Already current")
    return before, changes


def replace(path, data, work):
    with tempfile.NamedTemporaryFile(dir=work, delete=False) as stream:
        stream.write(data)
        temp = Path(stream.name)
    if path.exists():
        temp.chmod(path.stat().st_mode & 0o777)
    temp.replace(path)


def finish(work, label):
    backup = work.with_name(".master-workflow-" + label + "-" + uuid.uuid4().hex)
    work.rename(backup)
    print("Backup:", backup)


def recover(target):
    work = target / PENDING
    if work.is_symlink() or not work.is_dir():
        raise ValueError("No regular pending directory")
    raw = read(work / "journal.json")
    if raw is None:
        finish(work, "unstarted")
        return
    journal = json.loads(raw)
    if not isinstance(journal, dict) or not journal or set(journal) - {MASTER, AGENTS}:
        raise ValueError("Invalid recovery journal")
    undo = {}
    for name, hashes in journal.items():
        original = read(work / name)
        current = read(target / name)
        if not isinstance(hashes, list) or len(hashes) != 2 or digest(original) != hashes[0]:
            raise ValueError(f"Invalid backup for {name}")
        if current != original:
            if digest(current) != hashes[1]:
                raise ValueError(f"{name} changed since interruption. Review {work} manually.")
            undo[name] = original
    for name, original in undo.items():
        if original is None:
            (target / name).rename(work / ("installed-" + uuid.uuid4().hex))
        else:
            replace(target / name, original, work)
    finish(work, "rolled-back")


def install(target, before, changes):
    work = target / PENDING
    work.mkdir(mode=0o700)
    print("Pending backup:", work, flush=True)
    try:
        journal = {}
        for name, content in changes.items():
            if before[name] is not None:
                (work / name).write_bytes(before[name])
            journal[name] = [digest(before[name]), digest(content)]
        replace(work / "journal.json", json.dumps(journal).encode(), work)
        for name, content in changes.items():
            if any(read(target / k) != v for k, v in before.items()):
                raise ValueError("Target changed during update")
            replace(target / name, content, work)
            before[name] = content
        if any(read(target / k) != v for k, v in before.items()):
            raise ValueError("Target changed during verification")
    except BaseException:
        recover(target)
        raise
    finish(work, "backup")


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("validate")
    commands.add_parser("package")
    commands.add_parser("npm")
    commands.add_parser("inspect").add_argument("target", type=Path)
    update = commands.add_parser("update", allow_abbrev=False)
    update.add_argument("target", type=Path)
    update.add_argument("--apply", action="store_true")
    recovery = commands.add_parser("recover", allow_abbrev=False)
    recovery.add_argument("target", type=Path)
    recovery.add_argument("--apply", action="store_true", required=True)
    args = parser.parse_args()
    if hasattr(args, "target"):
        target = args.target.resolve(strict=True)
        if (not target.is_dir() or target == ROOT or
                any(part.casefold() == ".master" for part in target.parts) or
                any(target.is_relative_to(ROOT / folder) for folder in ("templates", "dist"))):
            raise ValueError("Select a consuming project directory outside mission records")
        if args.command == "recover":
            return recover(target)
        if os.path.lexists(target / PENDING):
            raise ValueError(f"Pending update at {target / PENDING}. Inspect before running recover TARGET --apply")
        known = (read(ROOT / "baselines.sha256") or b"").decode().splitlines()
        if args.command == "inspect":
            inspect_target(target, known)
            return
    version, files = release(ROOT)
    print(f"Static checks passed for {version}. No live mission tested.")
    if args.command == "package":
        package(ROOT, version, files)
    elif args.command == "npm":
        npm_assets(ROOT, version, files)
    elif args.command == "update":
        before, changes = plan(target, files, known)
        if changes and args.apply:
            install(target, before, changes)
        elif changes:
            print("Preview only. Use --apply to install.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as error:
        sys.exit(f"Error: {error}")
