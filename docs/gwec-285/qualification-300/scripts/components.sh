run(){
  name=$1; dir=$2; shift 2
  (cd "$dir" && "$@") >"$D/$name" 2>&1
  echo $? >"$D/$name.exit"
}
export PATH=$HOME/.rustup/toolchains/1.100.1-aarch64-apple-darwin/bin:$PATH
run action Action-new cargo test --offline --locked --release --lib --test outcome_observation --test execution_journal --test installed_deployment
run causal Causal-new/prototype "$PY" -m unittest -v test_receiver_history test_checkpoint test_outcome_observer test_native_receiver_session
run actionlean Action-new elan run leanprover/lean4:v4.35.0 lean formal/BrowserMCP.lean
run exact Kline bash Proofs/ExactAction/check.sh
run tasklean Kline/Proofs/TaskCore bash -ec 'export LEAN_PATH=$PWD; for m in Model Theorems Check;do lean -DwarningAsError=true -o "$m.olean" "$m.lean";done'
export PATH=$HOME/.rustup/toolchains/1.99.1-aarch64-apple-darwin/bin:$PATH
run task Kline/Packages/KlineTaskCore cargo test --offline --locked
run channel Kline/Tools/kline-mcp-channel cargo test --offline --locked
run migration . bash "$Q/scripts/migrate.sh"
