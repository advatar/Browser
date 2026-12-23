"""Append one test to a disposable Auctor export. Reuse its real process fixture."""

import os, sys, subprocess, tempfile
from pathlib import Path


def extend(path):
    original = path.read_text()
    name = "testGapSurvivesOwnedDatabaseProcessRestart"
    new = "testGWECRevokedAfterDatabaseRestart"
    a = original.index("    func " + name)
    b = original.index("        do { try await store.receiveRevocationFeed", a)
    end = original.index("    #endif", b)
    case = (
        original[a:b].replace(name, new)
        + """
        let revoke = try f.verified(config,seq:2,previous:"event:1",id:"event:2",revoke:true)
        try await store.receiveRevocationFeed(revoke)
        let committed = try await store.principalTrust()
        XCTAssertEqual(committed.revision,2)
        XCTAssertEqual(try PrincipalJSON.parse(committed.document)["status"]["consent:1"], .integer(2))
        func requireRevoked(_ guardState: AuctorIDJAGNegativeFeedGuard) async throws {
            do {
                _ = try await guardState.observe(holder:config.executingAgentID,audience:config.executionAudience)
                XCTFail("revoked reference observed as current")
            } catch AuctorIDJAGFeedError.revoked { }
        }
        try await requireRevoked(initial)
        try await helper.stopService(firstProcess)
        let restarted = try await start()
        let reopened = source()
        let retained = try await reopened.principalTrust()
        XCTAssertEqual(committed.document, retained.document)
        XCTAssertEqual(retained.revision,2)
        try await reopened.receiveRevocationFeed(revoke)
        let heartbeat = FeedFixture()
        try await reopened.receiveRevocationFeed(heartbeat.verified(config,seq:3,previous:"event:2",id:"event:3"))
        let after = try AuctorIDJAGNegativeFeedGuard(source:reopened,configuration:config,expectedEpochs:["consent:1":epoch])
        try await requireRevoked(after)
        let final = try await reopened.principalTrust()
        XCTAssertEqual(final.revision,2)
        XCTAssertEqual(final.document,committed.document)
        try await helper.stopService(restarted)
    }
"""
    )
    if new in original:
        raise ValueError("test already present")
    path.write_text(original[:end] + case + original[end:])


if __name__ == "__main__":
    source, database = map(Path, sys.argv[1:])
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "owner"
        subprocess.run(
            ["git", "clone", "-q", "--local", "--no-checkout", source, root], check=True
        )
        subprocess.run(
            [
                "git",
                "checkout",
                "-q",
                "--detach",
                "9e1b53c40247daeac06a3aa94e1d817b6a913a2a",
            ],
            cwd=root,
            check=True,
        )
        extend(root / "Tests/AuctorOperationalTests/RevocationFeedTests.swift")
        subprocess.run(
            [
                "swift",
                "test",
                "--jobs",
                "4",
                "--disable-automatic-resolution",
                "--filter",
                "testGWECRevokedAfterDatabaseRestart|testGapSurvivesOwnedDatabaseProcessRestart",
            ],
            env=dict(os.environ, AUCTOR_SURREAL_RESTART_BINARY=str(database.resolve())),
            cwd=root,
            check=True,
        )
