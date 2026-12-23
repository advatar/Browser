#!/bin/bash
# Supplement with the owner's opt-in signed enrollment and database restart cases.
set -eu -o pipefail
umask 077
export PATH="$HOME/.rustup/toolchains/1.100.1-aarch64-apple-darwin/bin:$PATH"
variant=${1:-Action-reviewed}
(cd "$variant" && cargo test --offline --locked --release --test live_current_authority --no-run -j 3)
AUCTOR_CURRENT_LEASE_ACTION_BINARY=$("$PY" -B "$Q/scripts/select_host.py" "$PWD/$variant/target/release" live_current_authority)
AUCTOR_CURRENT_LEASE_DECIDE_BINARY=$("$PY" -B "$Q/scripts/select_host.py" "$PWD/Decide-new/target/release" evolution)
export AUCTOR_CURRENT_LEASE_ACTION_BINARY AUCTOR_CURRENT_LEASE_DECIDE_BINARY
export AUCTOR_SURREAL_RESTART_BINARY=$D/db/surreal SURREAL_BIN=$D/db/surreal AUCTOR_ENROLLMENT_COMPOSED=1
export AUCTOR_CURRENT_LEASE_WORKDIR=$D/authority SWIFTPM_ISOLATION=--disable-automatic-resolution
cd Auctor-pin
"$PY" scripts/qualify-current-authority.py
for case in testSignedEnrollmentComposesThroughNativeDecideAndFinalAction testGapSurvivesOwnedDatabaseProcessRestart; do
    grep -F "$case]' passed (" "$D/authority/tests.log"
done
