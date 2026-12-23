export PATH=$HOME/.rustup/toolchains/1.100.1-aarch64-apple-darwin/bin:$PATH
(cd Decide-new && cargo test --offline --locked --release --features principal-facts-http --lib --test evolution --test authority_formula --test current_authority_pin --test effects --test semantic_effect) >$D/decide 2>&1
echo $? >$D/decide.exit
export ALIGN_INTERVENTION_LATTICE=$PWD/Align/contracts/intervention/lattice-v1.json
(cd Decide-new && cargo test --offline --locked --release --features principal-facts-http --lib align_corpus -- --ignored) >$D/decisionLattice 2>&1
echo $? >$D/decisionLattice.exit
