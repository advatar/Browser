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

    def change_log(self, name, content, update=None):
        path = self.root / (name + ".log")
        path.write_bytes(content)
        digest = hashlib.sha256(content).hexdigest()
        sums = self.root / "checksums.json"
        sums.write_text(json.dumps({**json.loads(sums.read_bytes()), path.name: digest}))
        report = json.loads((self.root / "qualification.json").read_bytes())
        for gate in report["gates"]:
            if gate["gate"] == name:
                gate["log"]["sha256"] = "sha256:" + digest
            if update:
                update(gate)
        self.replace("qualification.json", report)

    def test_rehashed_missing_engine_observations(self):
        for name in verify.ENGINES:
            original = (self.root / (name + ".log")).read_bytes()
            for field in ("engine_version", "document_transport", "blocked_requests_observed"):
                with self.subTest(name=name, field=field):
                    row = json.loads(original)
                    del row[field]
                    self.change_log(name, json.dumps(row).encode())
                    with self.assertRaisesRegex(ValueError, name):
                        verify.verify(self.root)
                    self.change_log(name, original)

    def test_rehashed_wrong_refusal_counts(self):
        for name in verify.ENGINES:
            original = (self.root / (name + ".log")).read_bytes()
            for count in (0, True, 5):
                with self.subTest(name=name, count=count):
                    row = json.loads(original)
                    row["blocked_requests_observed"] = count
                    self.change_log(name, json.dumps(row).encode())
                    with self.assertRaisesRegex(ValueError, name):
                        verify.verify(self.root)
                    self.change_log(name, original)

    def test_rehashed_missing_or_replaced_test(self):
        for name in verify.TESTS:
            original = (self.root / (name + ".log")).read_bytes()
            lines = original.splitlines(keepends=True)
            for replacement in (b"", lines[1], lines[0].replace(b"test_", b"test_other_", 1)):
                with self.subTest(name=name, replacement=replacement):
                    self.change_log(name, replacement + b"".join(lines[1:]))
                    with self.assertRaisesRegex(ValueError, name):
                        verify.verify(self.root)
                    self.change_log(name, original)

    def test_consistent_but_unpinned_runner(self):
        name = "actual_navigation_native_webkit"
        row = json.loads((self.root / (name + ".log")).read_bytes())
        row["runner_sha256"] = "sha256:" + "0" * 64

        def change(gate):
            for key in ("runner_sha256", "runner_sha256_after"):
                if key in gate:
                    gate[key] = row["runner_sha256"]
        self.change_log(name, json.dumps(row).encode(), change)
        with self.assertRaisesRegex(ValueError, "runner"):
            verify.verify(self.root)
