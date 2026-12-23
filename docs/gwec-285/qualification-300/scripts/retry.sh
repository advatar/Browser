set -eu
name=${1:?}
test ! -e "$D/$name"
mkdir "$D/$name"
for f in positive poslog pos.exit audit audit.err audit.exit;do if [ -e "$D/$f" ];then mv "$D/$f" "$D/$name/";fi;done
set +e
bash "$Q/scripts/session.sh" positive 1 >"$D/poslog" 2>&1
echo $? >"$D/pos.exit"
"$PY" Align/conformance/v2/governed_execution/audit_receiver_session.py "$D/positive" >"$D/audit" 2>"$D/audit.err"
echo $? >"$D/audit.exit"
