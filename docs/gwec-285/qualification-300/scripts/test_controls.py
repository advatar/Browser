import unittest, tempfile, shutil, copy
from pathlib import Path
from model import Model
import gate, json, os
from foreground import listener


class Controls(unittest.TestCase):
    def test_listener_coalesced_output(self):
        r, w = os.pipe()
        with os.fdopen(r, "rb") as stream:
            with os.fdopen(w, "wb") as source:
                source.write(b"port=1234\nstate_root=unset\n")
            self.assertEqual(listener(stream), "port=1234")
            self.assertEqual(os.read(r, 256), b"state_root=unset\n")
            with self.assertRaises(EOFError):
                listener(stream)

    def test_missing_and_ambiguous_binary(self):
        from select_host import unique

        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            with self.assertRaises(ValueError):
                unique(root, "feed")
            for n in ("a", "b"):
                f = root / ("feed-" + n)
                f.touch(mode=0o700)
                if n == "a":
                    self.assertEqual(unique(root, "feed"), f)
            with self.assertRaises(ValueError):
                unique(root, "feed")

    def test_cleanup_refuses_unsafe_or_live(self):
        from drain import cleanup

        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            d = root / "feed-mcp_control"
            d.mkdir()
            (d / "receiver-ready.json").touch()
            with self.assertRaises(ValueError):
                cleanup(root, 0)
            (d / "receiver-observations.json").write_text(
                json.dumps({"receiverPid": os.getpid()})
            )
            with self.assertRaises(TimeoutError):
                cleanup(root, 0)
            (root / "feed-mcp_link").symlink_to(d)
            with self.assertRaises(ValueError):
                cleanup(root, 0)

    def test_partial_readback(self):
        from partial import readback

        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            d = root / "positive/feed-mcp_control"
            d.mkdir(parents=True)
            data = {
                "requests": 1,
                "connections": [{"processed": True, "application_bytes": 8}],
            }
            (d / "receiver-observations.json").write_text(json.dumps(data))
            (d / "report-release.json").write_text("{")
            (row,) = readback(root)
            self.assertEqual(
                row["direct"], dict(requests=1, processed=1, application_bytes=8)
            )
            self.assertEqual(row["report-release"], "INDETERMINATE")

    def test_comparison_keeps_differences(self):
        from compare import differences

        self.assertEqual(
            list(differences({"n": [0]}, {"n": [False]})), [["/n/0", 0, False]]
        )
        self.assertEqual(list(differences({"x": None}, {})), [["/x", "missing second"]])

    def test_unavailable(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            log = root / "log"
            log.write_text("missing binary")
            out = root / "receipt"
            self.assertEqual(gate.evaluate(root, log, 127, out), 1)
            result = gate.load(out.with_suffix(".json"))
            self.assertFalse(result["release_eligible"])
            self.assertTrue(
                all(
                    x["outcome"] == "BLOCKED" and x["executed"] is False
                    for x in result["mandatory"]
                )
            )

    def test_out_of_order(self):
        with self.assertRaises(ValueError):
            Model().step("x", "verified", "a")

    def test_expiry_is_not_spend_proof(self):
        from model import evidence_by_requirement

        rows = [{"retry": "replayed_authorization"} for _ in range(5)]
        self.assertIn("replay", evidence_by_requirement({"positive": rows}))
        rows[2]["retry"] = "expired"
        self.assertNotIn("replay", evidence_by_requirement({"positive": rows}))

    def test_claim_integrity(self):
        from assurance import check

        root = Path(__file__).resolve().parents[1]
        m = gate.load(root / "qualification.json")
        m.pop("corrected_action", None)
        from model import evidence_by_requirement
        from coverage import rows

        obs = gate.load(root / "results/observations.json")
        m["requirements"] = rows(
            m["repositories"],
            obs["checks"],
            evidence_by_requirement(obs),
            obs["installed"],
        )
        check(root, m)
        for change in (
            "evidence",
            "coverage",
            "mandatory_checks",
            "scenarios",
            "component_verdicts",
        ):
            changed = copy.deepcopy(m)
            if change == "evidence":
                changed[change].clear()
            elif change == "coverage":
                changed[change]["integrated"] = 1
            elif change == "mandatory_checks":
                changed[change].pop()
            elif change == "scenarios":
                changed[change][0]["verdict"] = "PASS"
            else:
                changed[change]["B"] = "PASS"
            with self.assertRaises(ValueError):
                check(root, changed)

    def test_missing_profile(self):
        from profile_report import results

        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            observed = results(root, root / "missing", 0, 0)
            for key in ("enrollment", "restart"):
                self.assertEqual(observed[key]["verdict"], "NOT QUALIFIED")
            self.assertFalse(observed["release_eligible"])

    def test_unknown(self):
        m = Model()
        for e in (
            "reserve",
            "dispatch",
            "lost",
            "missing",
            "conflict",
            "restart",
            "unsigned",
        ):
            m.step("x", e)
        self.assertEqual(m.states["x"], "UNKNOWN")
        with self.assertRaises(ValueError):
            m.step("x", "dispatch")

    def test_claim(self):
        for a, b in [("x", "y"), ("y", "x")]:
            m = Model()
            for n in (a, b):
                for e in ("reserve", "dispatch", "reply"):
                    m.step(n, e)
            for _ in range(2):
                self.assertEqual(m.step(a, "verified", "e"), "CONFIRMED")
            self.assertEqual(m.step(b, "verified", "e"), "UNKNOWN")

    def test_evidence(self):
        root = Path(__file__).resolve().parents[1] / "evidence"
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "fixture"
            shutil.copytree(root / "effect", p)
            log = p / "test.log"
            examples = gate.load(root.parent / "results/observations.json")[
                "summaries"
            ]["examples"]["lines"]
            historical = (root / "effect.log").read_text()
            if gate.pin["steps"][-1] not in historical:
                historical += "\n".join([gate.pin["steps"][-1], *examples]) + "\n"
            log.write_text(historical)
            r = gate.collect(p, log, 0)
            self.assertTrue(gate.verify(r, p, log))
            self.assertFalse(gate.verify(gate.collect(p, log, 1), p, log))
            lines = historical.splitlines(True)
            misplaced = "".join(l for l in lines if "Executed " not in l) + "".join(
                l for l in lines if "Executed " in l
            )
            for changed in [
                misplaced,
                "".join(lines[:-1]),
                historical.replace("0 ignored", "1 ignored"),
                historical.replace("0 failures", "1 failures", 1),
            ]:
                log.write_text(changed)
                self.assertFalse(gate.verify(gate.collect(p, log, 0), p, log))
            log.write_text(historical)
            manifest = p / "manifest.json"
            original = manifest.read_bytes()
            for field in ("platform", "toolchains", "limits"):
                m = json.loads(original)
                del m[field]
                manifest.write_text(json.dumps(m))
                self.assertFalse(gate.verify(r, p, log))
            manifest.write_bytes(original)
            for k, v in [
                ("schema", "unknown"),
                ("revision", "0" * 40),
                ("mandatory", []),
                ("exit", False),
            ]:
                self.assertFalse(gate.verify(dict(r, **{k: v}), p, log))
            for v in ["BLOCKED", "FAIL", "INDETERMINATE", "SKIPPED"]:
                x = copy.deepcopy(r)
                x["mandatory"][1]["outcome"] = v
                self.assertFalse(gate.verify(x, p, log))
            (p / "core/python.json").write_bytes(b"{}")
            self.assertFalse(gate.verify(r, p, log))

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            gate.unique([("a", 1), ("a", 1)])


if __name__ == "__main__":
    unittest.main()
