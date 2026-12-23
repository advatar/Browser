set -eu -o pipefail
export PATH=$HOME/.rustup/toolchains/1.100.1-aarch64-apple-darwin/bin:$PATH
base=$PWD
export D="$D/fixed"
mkdir -p "$D/src/Action-new"
ln -s "$base/../db" "$D/db"
for name in Decide-new Causal-new Auctor-pin Align UIK Effect-pin;do ln -s "$base/$name" "$D/src/$name";done
cd "$D/src"
git -C "$BASE/Action" archive 4681e1ed338ba2b84e5d9d0a5996dad1ffa6f808 | tar xf - -C Action-new
run(){
    name=$1;shift
    set +e
    "$@" >"$D/$name" 2>&1
    echo $? >"$D/$name.exit"
    set -e
}
export ALIGN_INTERVENTION_LATTICE=$PWD/Align/contracts/intervention/lattice-v1.json
cd Action-new
run full cargo test --offline --locked --release
run lattice cargo test --offline --locked --release --lib align_corpus -- --ignored
cd ..
host=$("$PY" -B "$Q/scripts/select_host.py" "$PWD/Action-new/target/release" feed_host)
run abandoned "$PY" -B "$Q/scripts/receiver_test.py" "$host"
run journal bash "$Q/scripts/journal.sh"
scratch=$(mktemp -d /private/tmp/gq.XXXXXX)
parent=$D
trap 'rm -rf "$scratch"' EXIT
ln -s "$D/db" "$scratch/db"
export D=$scratch
run poslog bash "$Q/scripts/session.sh" positive 1
run audit "$PY" Align/conformance/v2/governed_execution/audit_receiver_session.py "$D/positive"
run neglog bash "$Q/scripts/session.sh" negative 0
run uik.log bash "$Q/scripts/uik.sh"
for receipt in "$D"/*.cleanup;do if [[ -f "$receipt" ]];then cp "$receipt" "$parent/";fi;done
for result in "$D"/*.exit;do cp "$result" "$parent/";done
"$PY" "$Q/scripts/partial.py" "$D" >"$parent/partial.json"
"$PY" "$Q/scripts/model.py" "$D" >"$parent/model"
for result in "$parent"/*.exit;do test "$(cat "$result")" = 0;done
