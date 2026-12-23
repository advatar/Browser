# Local qualification of the pinned fixtures

Run from docs/gwec-285/qualification-300. Use a disposable unlocked GUI account for any managed activation. Never move a live receiver directory. Preserve split history. The owner pins, cache, database checksum, Python and Swift requirements are in the parent reproduction guide. The local Action commit must be present. No workflow runs are needed.

```sh
bash scripts/campaign.sh "$HOME/dev/advatar"
```

This command chains the primary, enrollment and restart profiles. Its first output is a private working directory. Read main.log and enroll.log to locate individual run directories. The primary report is validated before exit 2, which means incomplete. Other nonzero statuses require inspection. A preflight refusal records the missing prerequisite and gives zero scenario credit. An unavailable Python installation may prevent the Python reports. Keep raw logs private. Successful collection removes disposable service data. After interruption verify owned jobs have stopped before disposing of scratch data.

The new gate checks 18 phases including independent examples. Run it separately with a fresh output directory. It exits zero only for local conformance. The programme release flag stays false.

```sh
bash scripts/effect.sh "$HOME/dev/advatar/Effect" "$(mktemp -d)/effect"
python3.12 -B scripts/test_controls.py -v
python3.12 -B scripts/validate.py results/301/first
python3.12 -B scripts/validate.py results/301/second
python3.12 -B scripts/validate.py results/301/final
python3.12 -B scripts/compare.py results/301/second results/301/final
python3.12 -B results/301/test_watch.py
python3.12 -B scripts/compare.py results/301/first results/301/second
```

The root report predates these checks. Use its original validator at e0776d55 for historical verification. The new manifests bind the final evaluator files. A re-evaluation cannot establish which earlier harness wrote a raw file. Check the execution notes before treating runs as like-for-like. Comparison retains changes in identifiers, evidence, timings, checks and array lengths. The primary claims exclude independent external reproduction.

Additional probes used during investigation included the following commands in the exported Kline tree. The deployment tests require both debug products and a private owner-only ancestor. The migration script builds them there. The image comparison needs both release trees before disposal.

```sh
swift test --package-path Packages/KlineCore --disable-automatic-resolution --jobs 4 --filter 'KlineHostKitTests|GWECOutcomeTests'
bash scripts/deployment/qualify_migration.sh
```

For the additional test of revoked authority, scripts/revoked.py creates a clean Auctor clone and adds only a test using the pinned process fixture. The two test names must each occur in an actual XCTest pass record. The process restart, terminal revocation, stable revision, duplicate event and subsequent heartbeat are checked against the real authority store. No fabricated issuer outcome or signing key is part of the evidence.

The uninterrupted invocation returned 2. Run `python3.12 -B results/301/test_campaign.py -v` for assertions specific to these retained trials, including the earlier incomplete termination. These checks detect changes to the recorded observations. They neither execute a new service nor establish a release verdict.
