export PATH=$HOME/.rustup/toolchains/1.100.1-aarch64-apple-darwin/bin:$PATH
export ALIGN_INTERVENTION_LATTICE=$PWD/Align/contracts/intervention/lattice-v1.json
(cd Action-new && cargo test --locked --offline --release --lib align_corpus -- --ignored) >$D/lattice 2>&1
echo $? >$D/lattice.exit
(cd Align/conformance/v2/governed_execution && "$PY" -m unittest -v test_receiver_attribution_v2 test_independent_outcome_observation && node check_recovery_vectors.mjs) >$D/align 2>&1
echo $? >$D/align.exit
(export PYTHONPATH=$PWD/KlineBench/src; cd Browser/docs/gwec-285 && python3.12 -m unittest -v test_verify && python3.12 verify.py) >$D/browser 2>&1
echo $? >$D/browser.exit
(cd Effect-pin && python3.12 "$Q/scripts/examples.py") >"$D/examples" 2>&1
echo $? >"$D/examples.exit"
elan run leanprover/lean4:v4.35.0 lean "$Q/scripts/Claim.lean" >"$D/claim" 2>&1
echo $? >"$D/claim.exit"
(cd Kline/Tools/kline-mcp-channel && export PATH=$HOME/.rustup/toolchains/1.99.1-aarch64-apple-darwin/bin:$PATH && export ACTION_REPO=$BASE/Action SWIFT_OUTCOME_TEST=$D/read && swiftc -swift-version 6 -warnings-as-errors ../../Packages/KlineCore/Sources/KlineCapabilities/GWECFixtureMCPWire.swift tests/ReadOutcome.swift -o "$SWIFT_OUTCOME_TEST" && cargo test --offline --locked exported_action_outcomes -- --ignored) >$D/outcome 2>&1
echo $? >$D/outcome.exit
bash "$Q/scripts/formal.sh"
