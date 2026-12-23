#!/bin/bash
# Run only against the clean exported siblings in a private qualification directory.
set -eu -o pipefail
umask 077
export PATH="$HOME/.rustup/toolchains/1.100.1-aarch64-apple-darwin/bin:$PATH"
export Q=$(cd "$(dirname "$0")/.." && pwd)
export BASE=$(cd "${1:?checkout parent}" && pwd)
export PY=${PY:-$BASE/gwec-222-20261219T0353Z/py/bin/python}
export D=$(cd "${2:?qualification directory}" && pwd)
cd "$D/src"
export GWEC_HOST_VARIANT=Action-reviewed
if [[ ! -d Action-reviewed ]];then
    mkdir Action-reviewed
    git -C "$BASE/Action" archive 4681e1ed338ba2b84e5d9d0a5996dad1ffa6f808 | tar xf - -C Action-reviewed
fi
# Check the complete exported source tree, excluding only Cargo output.
"$PY" - "$BASE/Action" <<'PY'
import subprocess,sys,tarfile,pathlib
root=pathlib.Path('Action-reviewed')
with subprocess.Popen(['git','-C',sys.argv[1],'archive','4681e1ed338ba2b84e5d9d0a5996dad1ffa6f808'],stdout=subprocess.PIPE) as p:
    expected=set()
    with tarfile.open(fileobj=p.stdout,mode='r|') as t:
        for entry in t:
            if entry.isdir():continue
            f=root/entry.name
            if not entry.isfile() or f.is_symlink() or f.read_bytes()!=t.extractfile(entry).read():
                raise SystemExit('changed export')
            expected.add(f)
    if p.wait() or expected!={f for f in root.rglob('*') if f.is_file() and f.relative_to(root).parts[0]!='target'}:
        raise SystemExit('unexpected export')
PY
(cd Action-reviewed && cargo test --offline --locked --release -j 3 --test feed_host --no-run)
# Keep each owner scratch directory serial across the baseline and this supplement.
if [[ ! -f "$D/neg.exit" ]]; then
    for ((i=0;i<900;i++)); do
        [[ ! -f "$D/neg.exit" ]] || break
        sleep 2
    done
    test -f "$D/neg.exit"
fi
export D="$D/reviewed"
mkdir "$D"
ln -s "$PWD/../db" "$D/db"
run(){
    name=$1;shift
    set +e
    "$@" >"$D/$name" 2>&1
    echo $? >"$D/$name.exit"
    set -e
}
run pos bash "$Q/scripts/session.sh" positive 1
run audit "$PY" Align/conformance/v2/governed_execution/audit_receiver_session.py "$D/positive"
run neg bash "$Q/scripts/session.sh" negative 0
run uik.log bash "$Q/scripts/uik.sh"
"$PY" "$Q/scripts/partial.py" "$D" >"$D/partial.json"
run model "$PY" "$Q/scripts/model.py" "$D"
for result in "$D"/*.exit;do test "$(cat "$result")" = 0;done
