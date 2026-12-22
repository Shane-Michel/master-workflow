"""Exercise a local release as a stand-in for a download, without a Codex session."""
from contextlib import redirect_stdout
import hashlib
import io
import json
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unittest
import zipfile

from scripts import kit


ROOT = Path(__file__).resolve().parents[1]
PAYLOAD = {"AGENTS.md", "AGENTS.addition.md", "MASTER.md", "LICENSE",
           "QUICKSTART.md", "CHANGELOG.md", "manifest.json"}
NOTICE = "licenses/MASTER-Workflow-Kit.txt"


def checksum(data, filename):
    return f"{hashlib.sha256(data).hexdigest()}  {filename}\n".encode()


def snapshot(root):
    return {p.relative_to(root): (p.stat().st_mtime_ns, p.read_bytes() if p.is_file() else None)
            for p in root.rglob("*")}


def unpack(archive, version, destination):
    """Verify and extract exactly the bytes checked, into a fresh sibling of the project."""
    data = archive.read_bytes()
    name = f"master-workflow-v{version}.zip"
    sidecar = archive.with_suffix(".zip.sha256").read_bytes()
    if archive.name != name or sidecar != checksum(data, name):
        raise ValueError("Invalid checksum or filename")
    with zipfile.ZipFile(io.BytesIO(data)) as bundle:
        members = bundle.infolist()
        if (len(members) != len(PAYLOAD) or set(bundle.namelist()) != PAYLOAD or
                any(m.orig_filename != m.filename or not stat.S_ISREG(m.external_attr >> 16)
                    for m in members)):
            raise ValueError("Unexpected archive entry")
        files = {m.filename: bundle.read(m) for m in members}
    manifest = json.loads(files["manifest.json"])
    if manifest["version"] != version or manifest["sha256"] != {
            k: hashlib.sha256(v).hexdigest() for k, v in files.items() if k != "manifest.json"}:
        raise ValueError("Release manifest mismatch")
    destination.mkdir(mode=0o700)
    for filename, content in files.items():
        (destination / filename).write_bytes(content)


class ManualSetup(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.assertFalse(self.root.is_relative_to(ROOT))
        self.target = self.root / "sample"
        self.target.mkdir()
        self.bundle = self.root / "unpacked"
        self.version, files = kit.release(ROOT)
        with redirect_stdout(io.StringIO()):
            kit.package(self.root, self.version, files)
        self.archive = self.root / "dist" / f"master-workflow-v{self.version}.zip"
        self.sidecar = self.archive.with_suffix(".zip.sha256")
        self.assertEqual(self.sidecar.read_bytes(), checksum(self.archive.read_bytes(), self.archive.name))

    def simulate(self):
        # Follow the manual steps for these known, conflict-free, non-Git fixtures only.
        unpack(self.archive, self.version, self.bundle)
        guide = (self.bundle / "QUICKSTART.md").read_text(encoding="utf8")
        for instruction in ("Manual setup", "AGENTS.addition.md", "AGENTS.override.md",
                            NOTICE, ".master/", ".master-workflow-*/"):
            self.assertIn(instruction, guide)
        override = self.target / "AGENTS.override.md"
        active = override if override.exists() and override.read_bytes().strip() else self.target / "AGENTS.md"
        backup = self.root / "backup"
        backup.mkdir(mode=0o700)
        for source in self.target.iterdir():
            (backup / source.name).write_bytes(source.read_bytes())
        if active.exists():
            local = active.read_bytes()
            eol = b"\r\n" if b"\r\n" in local else b"\n"
            addition = (self.bundle / "AGENTS.addition.md").read_bytes()
            instructions = local + addition.replace(b"\n", eol)
        else:
            instructions = (self.bundle / "AGENTS.md").read_bytes()
        (self.target / ".gitignore").write_bytes(b".master/\n.master-workflow-*/\n")
        (self.target / NOTICE).parent.mkdir()
        (self.target / NOTICE).write_bytes((self.bundle / "LICENSE").read_bytes())
        (self.target / "MASTER.md").write_bytes((self.bundle / "MASTER.md").read_bytes())
        active.write_bytes(instructions)
        self.assertEqual((self.target / NOTICE).read_bytes(), (ROOT / "LICENSE").read_bytes())
        self.assertEqual((self.target / "MASTER.md").read_bytes(), (ROOT / "templates/MASTER.md").read_bytes())
        self.assertEqual((self.target / ".gitignore").read_bytes().splitlines(), [b".master/", b".master-workflow-*/"])
        self.assertEqual(active.read_bytes().count(b"<!-- BEGIN MASTER WORKFLOW -->"), 1)

    def test_starter(self):
        self.simulate()
        addition = (ROOT / "templates/AGENTS.addition.md").read_bytes()
        self.assertEqual((self.target / "AGENTS.md").read_bytes(), b"# Project agent instructions\n\n" + addition)
        self.assertEqual({p.relative_to(self.target).as_posix() for p in self.target.rglob("*") if p.is_file()},
                         {"MASTER.md", "AGENTS.md", NOTICE, ".gitignore"})

    def test_existing_override(self):
        original = {"AGENTS.md": b"Keep this.", "AGENTS.override.md": b"Local policy.\r\n",
                    "LICENSE": b"Other terms", "package.json": b"{}"}
        for name, data in original.items():
            (self.target / name).write_bytes(data)
        self.simulate()
        loader = (ROOT / "templates/AGENTS.addition.md").read_bytes().replace(b"\n", b"\r\n")
        for name, data in original.items():
            self.assertEqual((self.root / "backup" / name).read_bytes(), data)
            expected = data + loader if name == "AGENTS.override.md" else data
            self.assertEqual((self.target / name).read_bytes(), expected)

    def assert_stopped(self, reason, error=ValueError):
        (self.target / "AGENTS.md").write_bytes(b"Preserve these rules.")
        before = snapshot(self.target)
        with self.assertRaisesRegex(error, reason):
            self.simulate()
        self.assertEqual(snapshot(self.target), before)
        self.assertFalse(self.bundle.exists())
        self.assertFalse((self.root / "backup").exists())

    def test_checksum_mismatch(self):
        self.archive.write_bytes(self.archive.read_bytes() + b"changed")
        self.assert_stopped("checksum")

    def test_missing_sidecar(self):
        self.sidecar.rename(self.root / "withheld")
        self.assert_stopped(r"\.sha256", FileNotFoundError)

    def test_wrong_filename_in_sidecar(self):
        self.sidecar.write_bytes(checksum(self.archive.read_bytes(), "other.zip"))
        self.assert_stopped("filename")

    def test_unsafe_archives_even_with_matching_checksums(self):
        original = self.archive.read_bytes()
        for entry in ("../sample/AGENTS.md", "source/AGENTS.md", "AGENTS.md"):
            with self.subTest(entry=entry):
                with zipfile.ZipFile(io.BytesIO(original)) as src, zipfile.ZipFile(self.archive, "w") as dst:
                    for info in src.infolist():
                        data = src.read(info)
                        if info.filename == "AGENTS.md":
                            info.filename = entry
                            if entry == "AGENTS.md":
                                info.external_attr = 0o120777 << 16
                                data = b"../sample/AGENTS.md"
                        dst.writestr(info, data)
                self.sidecar.write_bytes(checksum(self.archive.read_bytes(), self.archive.name))
                self.assert_stopped("Unexpected archive entry")


class UpdaterParity(unittest.TestCase):
    def test_shared_cases(self):
        cases = json.loads(Path(__file__).with_name("parity.json").read_bytes())
        loader = (ROOT / "templates/AGENTS.addition.md").read_bytes()
        for case in cases:
            with self.subTest(name=case["name"]), tempfile.TemporaryDirectory() as root:
                target = Path(root).resolve()
                self.assertFalse(target.is_relative_to(ROOT))
                rules = target / "AGENTS.md"
                original = case["text"].encode().replace(b"{{loader}}", loader)
                rules.write_bytes(original)
                before = snapshot(target)
                run = subprocess.run([sys.executable, "scripts/kit.py", "update", target, "--apply"],
                                     cwd=ROOT, capture_output=True)
                if case["refuse"]:
                    self.assertEqual(run.returncode, 1, run.stderr)
                    self.assertIn(b"Error:", run.stderr)
                    self.assertEqual(snapshot(target), before)
                else:
                    self.assertEqual(run.returncode, 0, run.stderr)
                    expected = original
                    if loader not in original:
                        eol = b"\r\n" if b"\r\n" in original else b"\n"
                        if not original.endswith(b"\n"):
                            expected += eol
                        expected += loader.replace(b"\n", eol)
                    self.assertEqual(rules.read_bytes(), expected)
