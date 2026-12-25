"""Black-box checks use an invented release in a temporary checkout."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile


class KitTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.target = self.root / "consumer"
        for directory in ("scripts", "docs", "templates", "consumer"):
            (self.root / directory).mkdir()
        shutil.copy(Path(__file__).resolve().parents[1] / "scripts/kit.py", self.root / "scripts")
        self.loader = b"<!-- BEGIN MASTER WORKFLOW -->\nRead MASTER.md at project root.\n<!-- END MASTER WORKFLOW -->\n"
        self.starter = b"# Project agent instructions\n\n" + self.loader
        self.master = b'# Test workflow v0.7\nState schema 9\n```json\n{"demo": true}\n```\n'
        self.sources = {
            "LICENSE": b"Example license",
            "templates/MASTER.md": self.master,
            "templates/AGENTS.addition.md": self.loader,
            "docs/CHANGELOG.md": b"## 0.7\nFixture\n## 0.6\nPrevious version 0.6",
            "docs/QUICKSTART.md": b"Test release 0.7",
            "release.json": b'{"version":"0.7","state_schema":9}',
            "README.md": b"Fixture", "AGENTS.md": b"PRIVATE",
        }
        for name, data in self.sources.items():
            (self.root / name).write_bytes(data)
        self.a = self.target / "AGENTS.md"
        self.m = self.target / "MASTER.md"

    def cli(self, *args, ok=True):
        result = subprocess.run([sys.executable, "scripts/kit.py", *args], cwd=self.root,
                                text=True, capture_output=True)
        out = result.stdout + result.stderr
        self.assertEqual(result.returncode, 0 if ok else 1, out)
        return out

    def apply_update(self, ok=True):
        return self.cli("update", self.target, "--apply", ok=ok)

    def snapshot(self):
        return {p.relative_to(self.target): (p.read_bytes(), p.stat().st_mtime_ns)
                for p in self.target.rglob("*") if p.is_file()}

    def test_new_preview_and_repeat(self):
        self.assertIn("Preview only", self.cli("update", self.target))
        self.assertEqual(list(self.target.iterdir()), [])
        self.apply_update()
        self.assertEqual(self.a.read_bytes(), self.starter)
        self.assertEqual(self.m.read_bytes(), self.master)
        snapshot = self.snapshot()
        self.assertIn("Already current", self.apply_update())
        self.assertEqual(snapshot, self.snapshot())

    def test_replace_and_preserve(self):
        old = b"local\r\n" + self.loader.replace(b"Read", b"Old").replace(b"\n", b"\r\n") + b"tail"
        self.a.write_bytes(old)
        self.m.write_bytes(b"approved old")
        (self.root / "baselines.sha256").write_text(hashlib.sha256(b"approved old").hexdigest())
        state = self.target / ".master/history"
        state.parent.mkdir()
        state.write_bytes(b"private")
        stamp = state.stat().st_mtime_ns
        output = self.apply_update()
        backup = next(self.target.glob(".master-workflow-backup-*"))
        self.assertIn(str(backup), output)
        self.assertEqual((backup / "AGENTS.md").read_bytes(), old)
        self.assertEqual((backup / "MASTER.md").read_bytes(), b"approved old")
        self.assertEqual(self.a.read_bytes(), old.replace(b"Old", b"Read"))
        self.assertEqual(self.m.read_bytes(), self.master)
        self.assertEqual((state.read_bytes(), state.stat().st_mtime_ns), (b"private", stamp))

    def test_append(self):
        self.a.write_bytes(b"project rules")
        self.apply_update()
        self.assertEqual(self.a.read_bytes(), b"project rules\n" + self.loader)

    def test_custom_master(self):
        self.m.write_bytes(b"local")
        self.assertIn("customized", self.apply_update(False))
        self.assertEqual(self.m.read_bytes(), b"local")
        self.assertFalse(self.a.exists())

    def test_ambiguous(self):
        for data in (self.loader * 2, b"```md\n" + self.loader + b"```", b"# MASTER orchestration", self.loader.splitlines()[0], self.loader.lower(),
                     b"\n".join(reversed(self.loader.splitlines())), b"Follow MASTER.md",
                     self.loader + b"# Master workflow", b"<!-- BEGiN MASTER WORKFLOW -->"):
            self.a.write_bytes(data)
            self.apply_update(False)
            self.assertEqual(self.a.read_bytes(), data)
            self.assertFalse(self.m.exists())

    def test_legacy_locations_preserve_lines_and_privacy(self):
        rules = "PRIVATE MASTER.md\n\n" + self.loader.decode() + "MA\u200bSTER.md\n.master/PRIVATE\n"
        self.a.write_bytes(rules.replace("\n", "\r\n").encode())
        before = self.snapshot()
        for out in (self.cli("inspect", self.target), self.cli("update", self.target, ok=False),
                    self.apply_update(False)):
            self.assertIn("AGENTS.md:1, AGENTS.md:6, AGENTS.md:7", out)
            self.assertNotIn("PRIVATE", out)
        self.assertEqual(before, self.snapshot())

    def test_shutdown_instructions_in_release(self):
        self.use_release_sources()
        self.apply_update()
        policy = " ".join(self.m.read_text(encoding="utf8").split())
        stop, recovery = policy.split("### Stopping a mission")[1].split("## 10.")
        for phrase in ("cleared goal, use `PAUSED`", "mission deadline or budget expires, use `LIMIT_REACHED`",
                       "Halt new work immediately", "only this mission's workers and processes",
                       "Verify ownership", "report any unresolved activity", "Respect read-only requests",
                       "Keep the mission stopped across resumes"):
            self.assertIn(phrase, stop)
        self.assertIn("during a wait or on resume, follow the shutdown procedure in section 9", recovery)
        self.assertIn("per-task retry limit stops retries for that task", recovery)

    def test_verification_and_recovery_in_installed_policy(self):
        # Static contract only. A client must exercise the workflow separately.
        self.use_release_sources()
        self.apply_update()
        policy = " ".join(self.m.read_text(encoding="utf8").split())
        for section, phrases in {
            2: ("Skip all file writes", "including checkpoints"),
            3: ("fixed effort in Persistent mode", "`--effort`", "Check local help and model support",
                "requested and runtime-confirmed values separately"),
            5: ("one master per mission and checkout", "stay read-only on shared resources"),
            7: ("stable operation ID", "safe job ID if exposed", "last status and time"),
            8: ("keeping the expected behavior fixed", "held-out data", "test selection",
                "Self-review cannot satisfy", "engineering quality separately", "review the change separately"),
            10: ("original job", "without resubmitting", "Verify the terminal result",
                 "block duplicate execution", "Older schema 2 records need no migration"),
        }.items():
            body = policy.split(f"## {section}. ", 1)[1].split(f"## {section + 1}. ", 1)[0]
            for phrase in phrases:
                with self.subTest(section=section, phrase=phrase):
                    self.assertIn(phrase, body)

    def test_override(self):
        override = self.target / "AGENTS.override.md"
        override.write_bytes(b"priority rules")
        self.assertIn("supersede", self.apply_update(False))
        self.assertEqual(override.read_bytes(), b"priority rules")
        self.assertFalse(self.m.exists())

    def test_symlink(self):
        self.a.symlink_to(self.root / "README.md")
        self.apply_update(False)
        self.assertFalse(self.m.exists())
        self.assertEqual(self.a.read_bytes(), b"Fixture")

    def interrupt(self, action):
        self.a.write_bytes(b"original")
        code = f"""
import kit, os
real = kit.replace
def replace(path, data, work):
    real(path, data, work)
    if path.name == 'MASTER.md':
        {action}
kit.replace = replace
kit.main()
"""
        return subprocess.run([sys.executable, "-c", code, "update", self.target, "--apply"],
                              cwd=self.root / "scripts", capture_output=True)

    def test_crash_recovery(self):
        self.assertEqual(self.interrupt("os._exit(77)").returncode, 77)
        self.assertEqual(self.m.read_bytes(), self.master)
        self.assertIn("Pending", self.apply_update(False))
        self.cli("recover", self.target, "--apply")
        self.assertFalse(self.m.exists())
        self.assertEqual(self.a.read_bytes(), b"original")
        self.apply_update()

    def test_intervening_edit(self):
        self.assertEqual(self.interrupt("os._exit(77)").returncode, 77)
        self.a.write_bytes(b"new work")
        snapshot = self.snapshot()
        self.cli("recover", self.target, "--apply", ok=False)
        self.assertEqual(snapshot, self.snapshot())

    def test_automatic_rollback(self):
        result = self.interrupt("raise OSError('injected')")
        self.assertIn(b"injected", result.stderr)
        self.assertFalse(self.m.exists())
        self.assertEqual(self.a.read_bytes(), b"original")
        self.apply_update()

    def test_validation(self):
        for path, old, new in [
            ("templates/MASTER.md", b"true", b"True"),
            ("templates/MASTER.md", b"schema 9", b"schema 8"),
            ("docs/QUICKSTART.md", b"0.7", b"0.8"),
            ("templates/AGENTS.addition.md", b"BEGIN", b"END"),
            ("templates/AGENTS.addition.md", b"root", b"folder"),
        ]:
            (self.root / path).write_bytes(self.sources[path].replace(old, new))
            self.cli("package", ok=False)
            (self.root / path).write_bytes(self.sources[path])
        self.assertFalse((self.root / "dist").exists())

    def test_artifacts(self):
        (self.root / "config.merge.toml").write_bytes(b"private")
        (self.root / ".master").mkdir()
        (self.root / ".master/log").write_bytes(b"private")
        self.cli("package")
        directory = self.root / "dist/master-workflow-v0.7"
        archive = directory.parent / (directory.name + ".zip")
        original = archive.read_bytes()
        expected = {Path(k).name: v for k, v in self.sources.items() if "/" in k}
        expected["LICENSE"] = self.sources["LICENSE"]
        expected["AGENTS.md"] = self.starter
        with zipfile.ZipFile(archive) as z:
            self.assertCountEqual(z.namelist(), [*expected, "manifest.json"])
            manifest = json.loads(z.read("manifest.json"))
            self.assertEqual(manifest, {"version": "0.7", "state_schema": 9,
                "sha256": {k: hashlib.sha256(v).hexdigest() for k, v in expected.items()}})
            for name, data in expected.items():
                self.assertEqual(z.read(name), data)
                self.assertEqual((directory / name).read_bytes(), data)
            self.assertEqual(z.read("manifest.json"), (directory / "manifest.json").read_bytes())
        (self.root / "dist").rename(self.root / "first")
        self.cli("package")
        self.assertEqual(original, archive.read_bytes())
        self.cli("package")

    def test_inspect_without_sources(self):
        (self.root / "templates").rename(self.root / "missing")
        self.a.write_bytes(b"Read MASTER.md")
        self.m.write_bytes(b"custom")
        snapshot = self.snapshot()
        output = self.cli("inspect", self.target)
        self.assertIn("Possible legacy section: True", output)
        self.assertIn("unknown", output)
        self.cli("update", self.target, "--apply", ok=False)
        self.assertEqual(snapshot, self.snapshot())

    def use_release_sources(self):
        source = Path(__file__).resolve().parents[1]
        for name in (*self.sources, "baselines.sha256"):
            shutil.copyfile(source / name, self.root / name)
        return source

    def test_schema_two_upgrade_preserves_interrupted_mission(self):
        self.use_release_sources()
        mission = self.target / ".master/missions/interrupted"
        mission.mkdir(parents=True)
        for seq, name in enumerate(("state.previous.json", "state.json"), start=7):
            state = {"schema_version": 2, "instructions_version": "1.2.1",
                     "mission_id": "interrupted", "checkpoint": {"sequence": seq},
                     "deadline_at": "2026-12-19T12:00:00Z", "runtime": {"client": None},
                     "counters": {"worker_starts": 31, "task_attempts": 95},
                     "tasks": [{"id": "T1", "status": "RUNNING", "assignment_id": "A3"}],
                     "extension": {"retain": True}}
            (mission / name).write_text(json.dumps(state))
        (mission / "verification.md").write_text("C1 passed before the correction")
        self.a.write_bytes(b"Local rules\n" + self.loader + b"More rules\n")
        self.m.write_bytes(self.master)
        known = self.root / "baselines.sha256"
        with known.open("a") as out:
            out.write(hashlib.sha256(self.master).hexdigest() + "\n")
        before = self.snapshot()
        self.assertIn("Preview only", self.cli("update", self.target))
        self.assertEqual(self.snapshot(), before)
        self.apply_update()
        after = self.snapshot()

        def history(snapshot):
            return {p: value for p, value in snapshot.items() if p.parts[0] == ".master"}

        self.assertEqual(history(before), history(after))
        loader = (self.root / "templates/AGENTS.addition.md").read_bytes()
        self.assertEqual(self.a.read_bytes(), b"Local rules\n" + loader + b"More rules\n")
        self.assertIn("recognized baseline", self.cli("inspect", self.target))
        self.assertIn("Already current", self.apply_update())

    def test_real_release_round_trip(self):
        source = self.use_release_sources()
        self.cli("validate")
        self.cli("package")
        version = json.loads((source / "release.json").read_bytes())["version"]
        package = self.root / "dist" / f"master-workflow-v{version}.zip"
        notice = (source / "LICENSE").read_bytes()
        project_license = self.target / "LICENSE"
        project_license.write_bytes(b"Independent project terms")
        self.apply_update()
        loader = (source / "templates/AGENTS.addition.md").read_bytes()
        with zipfile.ZipFile(package) as archive:
            self.assertEqual(archive.read("LICENSE"), notice)
            manifest = json.loads(archive.read("manifest.json"))
            self.assertEqual(manifest["sha256"]["LICENSE"], hashlib.sha256(notice).hexdigest())
            self.assertEqual(archive.read("AGENTS.md"), self.a.read_bytes())
            example = archive.read("MASTER.md").split(b"```json", 1)[1].split(b"```", 1)[0]
            state = json.loads(example)
            self.assertEqual(state["schema_version"], 2)
            self.assertEqual(state["instructions_version"], version)
            self.assertEqual(state["limits"], {"max_open_workers": 3, "max_worker_starts": 32,
                                               "max_task_attempts_total": 96, "max_attempts_per_task": 3})
        self.assertEqual(project_license.read_bytes(), b"Independent project terms")
        self.assertEqual(self.a.read_bytes(), b"# Project agent instructions\n\n" + loader)
        self.assertEqual(self.m.read_bytes(), (source / "templates/MASTER.md").read_bytes())
        self.assertIn("Already current", self.apply_update())

    def test_restore_existing_on_failure(self):
        self.m.write_bytes(b"old release")
        (self.root / "baselines.sha256").write_text(hashlib.sha256(b"old release").hexdigest())
        result = self.interrupt("raise OSError('injected')")
        self.assertIn(b"injected", result.stderr)
        self.assertEqual(self.m.read_bytes(), b"old release")
        self.assertEqual(self.a.read_bytes(), b"original")

    def test_corrupt_backup(self):
        self.assertEqual(self.interrupt("os._exit(77)").returncode, 77)
        (self.target / ".master-workflow-pending/AGENTS.md").write_bytes(b"damaged")
        snapshot = self.snapshot()
        self.cli("recover", self.target, "--apply", ok=False)
        self.assertEqual(snapshot, self.snapshot())

    def test_mission_directory_is_never_a_target(self):
        state = self.target / ".master/missions/one"
        state.mkdir(parents=True)
        self.cli("update", state, "--apply", ok=False)
        self.assertEqual(list(state.iterdir()), [])

    def test_reused_version_cannot_replace_a_release(self):
        self.cli("package")
        dist = self.root / "dist"
        def artifacts():
            return {p.relative_to(dist): p.read_bytes() for p in dist.rglob("*") if p.is_file()}
        original = artifacts()
        (self.root / "templates/MASTER.md").write_bytes(self.master + b"\nChanged instructions\n")
        self.assertIn("Different output", self.cli("package", ok=False))
        self.assertEqual(artifacts(), original)

    def test_mismatched_checkpoint_metadata_blocks_release(self):
        path = self.root / "templates/MASTER.md"
        for field in (b'"instructions_version":"0.6"', b'"schema_version":8'):
            with self.subTest(field=field):
                path.write_bytes(self.master.replace(b'"demo": true', field))
                self.assertIn("disagrees", self.cli("package", ok=False))
                self.assertFalse((self.root / "dist").exists())
