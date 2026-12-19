import hashlib
import json
import shutil
import tempfile
import unittest
from pathlib import Path
import verify


class Coverage(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = shutil.copytree(verify.ROOT, Path(folder.name) / "run")

    def replace(self, name, value):
        path = self.root / name
        path.write_text(json.dumps(value))
        sums = self.root / "checksums.json"
        data = json.loads(sums.read_bytes())
        data[name] = hashlib.sha256(path.read_bytes()).hexdigest()
        sums.write_text(json.dumps(data))

    def test_original(self):
        verify.verify(self.root)

    def test_each_required_file(self):
        for name in verify.FILES:
            with self.subTest(name=name):
                path = self.root / name
                content = path.read_bytes()
                path.unlink()
                with self.assertRaises(ValueError):
                    verify.verify(self.root)
                path.write_bytes(content)

    def test_missing_observation_even_if_rehashed(self):
        self.replace("oracles.json", [])
        with self.assertRaisesRegex(ValueError, "observations"):
            verify.verify(self.root)

    def test_duplicate_gate_even_if_rehashed(self):
        report = json.loads((self.root / "qualification.json").read_bytes())
        report["gates"][-1] = report["gates"][0]
        self.replace("qualification.json", report)
        with self.assertRaisesRegex(ValueError, "inventory"):
            verify.verify(self.root)
