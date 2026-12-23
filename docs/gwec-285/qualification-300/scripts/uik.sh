set -eu
mkdir "$D/uik"
ln -s "$PWD/Effect-pin" "$D/uik/Effect"
ln -s "$D/positive" "$D/uik/positive"
ln -s "$D/negative" "$D/uik/faults"
cd UIK/Conformance/continuity
"$PY" audit_local.py "$D/uik/Effect" "$D/positive" "$D/negative"
UIK_LOCAL_RUN="$D/uik" "$PY" -B -m unittest -v test_audit_local
