"""Release drift checks against independent copies of the canonical inputs."""
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from scripts import kit


class Build(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        for name in ("package.json", "loader-baselines.sha256", "baselines.sha256"):
            shutil.copyfile(kit.ROOT / name, self.root / name)
        (self.root / "cli").mkdir()
        self.version, self.files = kit.release(kit.ROOT)

    def build(self):
        kit.npm_assets(self.root, self.version, self.files)

    def test_npm_metadata(self):
        with self.assertRaisesRegex(ValueError, "npm version"):
            kit.npm_assets(self.root, "0.0.1", self.files)
        package = self.root / "package.json"
        meta = json.loads(package.read_bytes())
        meta["name"] = "@example/kit"
        package.write_text(json.dumps(meta))
        self.build()
        self.build()
        path = self.root / "cli/assets.json"
        data = json.loads(path.read_bytes())
        data["files"]["AGENTS.md"] = "unexpected"
        path.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "Different npm assets"):
            self.build()

    def test_unapproved_source(self):
        for name in ("AGENTS.addition.md", "MASTER.md"):
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "Review"):
                kit.npm_assets(self.root, self.version, {**self.files, name: b"modified"})

    def test_checksum_collision(self):
        dist = self.root / "dist"
        dist.mkdir()
        sidecar = dist / f"master-workflow-v{self.version}.zip.sha256"
        sidecar.write_bytes(b"other")
        with self.assertRaisesRegex(ValueError, "Different checksum"):
            kit.package(self.root, self.version, self.files)
        self.assertEqual(list(dist.iterdir()), [sidecar])
        self.assertEqual(sidecar.read_bytes(), b"other")
