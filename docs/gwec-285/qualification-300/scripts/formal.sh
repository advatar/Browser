export LEAN_NUM_THREADS=4
for m in ActionGate WorkflowComposition;do
  elan run leanprover/lean4:v4.37.0 lean "Kline/Proofs/$m.lean" >"$D/$m" 2>&1
  echo $? >"$D/$m.exit"
done
(cd Align/conformance/v2/governed_execution && "$PY" -m unittest -v test_gem test_evidence_profile test_recovery_capability test_recovery_git_observation test_outcome_restart test_browser_readback) >$D/gem 2>&1
echo $? >$D/gem.exit
