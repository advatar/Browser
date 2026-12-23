"""Regression assertions about these retained trials, never a release gate."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(name):
    return json.loads((ROOT / name).read_bytes())


class RetainedTrials(unittest.TestCase):
    def test_foreground_is_not_managed_execution(self):
        for run in ("first", "second", "final"):
            data = read(f"{run}/results/observations.json")
            self.assertEqual(data["managed_refusal"], "state_root_split")
            samples = [s for s in data["installed"] if "sample" in s]
            self.assertEqual([s["sample"] for s in samples], list(range(12)))
            for s in samples:
                self.assertIs(s["image_verified"], True)
                self.assertEqual([s[k] for k in ("health", "ready", "post", "shutdown")],
                                 [200, 200, 404, 0])
            m = read(f"{run}/qualification.json")
            self.assertIs(m["release_eligible"], False)
            journeys = [s for s in m["scenarios"] if s["id"].startswith("G")]
            self.assertEqual(len(journeys), 18)
            self.assertEqual({s["verdict"] for s in journeys}, {"BLOCKED"})

    def test_earlier_failure_preserved(self):
        old = read("second/results/correction.json")
        self.assertNotEqual(old["suites"]["poslog"], 0)
        rows = {r["case"]: r for r in old["readback"]}
        self.assertEqual(rows["feed-mcp_control"]["direct"]["processed"], 4)
        self.assertFalse(rows.get("feed-mcp_terminate", {}).get("report-release"))

    def test_corrected_readback(self):
        for file in ("correction", "owner-supplement"):
            data = read(f"final/results/{file}.json")
            self.assertEqual(data["cleanup"], {
                "positive": {"observed": 1, "pending": 0},
                "negative": {"observed": 7, "pending": 0}})
            rows = {r["case"].removeprefix("feed-mcp_"): r for r in data["readback"]}
            self.assertEqual(len(rows), 12)
            self.assertEqual(rows["control"]["direct"]["processed"], 5)
            for name in ("control", "initialized", "tools_list", "tools_call", "terminate"):
                release, retry = (rows[name]["report-" + k] for k in ("release", "retry"))
                self.assertEqual(release["states"], ["CONFIRMED"])
                self.assertEqual(retry["refusal"], "replayed_authorization")
                self.assertEqual(retry["before"], retry["after"])
            for name in ("binding", "drift", "expiry", "gap", "outage", "revoke"):
                self.assertEqual(rows[name]["direct"],
                                 {"requests": 0, "processed": 0, "application_bytes": 0})
            lost = rows["lost_reply"]
            self.assertEqual(lost["direct"]["processed"], 1)
            self.assertEqual(lost["report-release"]["states"], ["UNKNOWN"])

    def test_distinct_profiles(self):
        mcp = read("final/results/owner-supplement.json")
        other = read("final/profiles.json")
        self.assertNotEqual(mcp["authority_exit"], 0)
        self.assertNotEqual(mcp["action"], other["enrollment"]["revisions"]["Action"])
        self.assertIs(other["release_eligible"], False)
        for group in ("enrollment", "restart"):
            checks = other[group]["checks"]
            self.assertTrue(checks)
            self.assertEqual(other[group]["verdict"], "PASS")
            self.assertTrue(all(v is True for v in checks.values()))
        targets = other["enrollment"]["targets"]
        self.assertEqual([targets[n]["mutations"] for n in ("control", "revoke")], [1, 0])


if __name__ == "__main__":
    unittest.main()
