#!/bin/bash
set -eu -o pipefail
umask 077
export PYTHONDONTWRITEBYTECODE=1
export Q=$(cd "$(dirname "$0")/.." && pwd)
export BASE=$(cd "${1:?supply Advatar checkout parent}" && pwd)
export PRE=${PRE:-$BASE/gwec-222-20261219T0353Z}
export PY=${PY:-$PRE/py/bin/python}
export D=$(mktemp -d /private/tmp/gwec-run.XXXXXXXX)
echo "$D"
date -u +%FT%TZ >"$D/start"
blocked() {
  printf '{"programme":"GWEC","overall_verdict":"BLOCKED","release_eligible":false,"prerequisite":"%s","executed":false}\n' "$step" >"$D/preflight.json"
  printf '# BLOCKED\n\nPrerequisite failed — %s. No scenario credit.\n' "$step" >"$D/PREFLIGHT.md"
  exit 3
}
step=workspace
trap blocked ERR
mkdir "$D/src" "$D/db"
cd "$D/src"
export PATH=$HOME/.rustup/toolchains/1.99.1-aarch64-apple-darwin/bin:$PATH
export CARGO_BUILD_JOBS=4 LEAN_NUM_THREADS=4
for tool in jq swift python3.12 elan cargo git codesign node;do step=$tool; command -v "$tool" >/dev/null;done
step=toolchains
for version in 1.99.1 1.100.1; do
  for tool in rustc cargo;do
    "$HOME/.rustup/toolchains/$version-aarch64-apple-darwin/bin/$tool" --version | grep -F "$tool $version "
  done
done
step=platform
test "$(uname -sm)" = 'Darwin arm64'
step=surreal
test "$(shasum -a256 "$PRE/db.tgz"|cut -d' ' -f1)" = a5cd2def542cad710581c5ca6f03f0c67fc640e96c790b10ae850ed781d5b39c
tar xf "$PRE/db.tgz" -C "$D/db"
step=python
"$PY" -c 'import cryptography,jsonschema;assert cryptography.__version__=="51.0.1"'
step=pins
git -C "$BASE/Action" cat-file -e 4681e1ed338ba2b84e5d9d0a5996dad1ffa6f808^{commit}
jq -e 'length==10 and all(.[];test("^[0-9a-f]{40}$"))' "$Q/revisions.json" >/dev/null
while read -r name sha;do
  step=$name
  src=$BASE/$name
  dest=$name
  case $name in
    UniversalInteractionKit) src=$BASE/Packages/UniversalInteractionKit; dest=UIK;;
    Browser) src=$BASE/dBrowser;;
    Action|Causal|Decide) dest=$name-new;;
    Effect|Auctor) dest=$name-pin;;
  esac
  test "$(git -C "$src" rev-parse "$sha^{commit}")" = "$sha"
  if [[ $dest == *-pin ]];then
    git clone -q --local --no-checkout "$src" "$dest"
    git -C "$dest" checkout -q --detach "$sha"
  else
    mkdir "$dest"
    git -C "$src" archive "$sha" | tar xf - -C "$dest"
  fi
  echo "$name $sha" >>"$D/pins"
done < <(jq -r 'to_entries[]|.key+" "+.value' "$Q/revisions.json")
trap - ERR
set +e
(cd Kline/Packages/KlineCore && swift build --disable-automatic-resolution -c release --product kline-host) >$D/build.log 2>&1
echo $? >$D/build.exit
(cd Kline && python3.12 "$Q/scripts/install.py" "$(jq -r .Kline "$Q/revisions.json")") >$D/install3 2>&1
echo $? >$D/install.exit
bash "$Q/scripts/components.sh" &
components=$!
(cd Effect-pin && PYTHON=python3.12 EFFECT_GATE_EVIDENCE_DIR=$D/eff2 bash scripts/release-gate.sh) >$D/effect2 2>&1
echo $? >$D/effect2.exit
wait "$components"
bash "$Q/scripts/extra.sh"
export PATH=$HOME/.rustup/toolchains/1.100.1-aarch64-apple-darwin/bin:$PATH
(cd Action-new && cargo test --locked --release --test feed_host --no-run) >$D/actionbuild 2>&1
echo $? >$D/actionbuild.exit
(cd Decide-new && cargo test --locked --release --features principal-facts-http --test evolution --no-run) >$D/decidebuild 2>&1
echo $? >$D/decidebuild.exit
bash "$Q/scripts/session.sh" positive 1 >$D/poslog 2>&1
echo $? >$D/pos.exit
"$PY" Align/conformance/v2/governed_execution/audit_receiver_session.py "$D/positive" >$D/audit 2>$D/audit.err
echo $? >$D/audit.exit
bash "$Q/scripts/session.sh" negative 0 >$D/neglog 2>&1
echo $? >$D/neg.exit
bash "$Q/scripts/reviewed.sh" "$BASE" "$D" > "$D/extra-review" 2>&1
echo $? > "$D/extra-review.exit"
bash "$Q/scripts/authority.sh" > "$D/authority.log" 2>&1
echo $? > "$D/authority.exit"
bash "$Q/scripts/extra_decide.sh"
(cd UIK/Conformance/continuity && node stop.test.mjs) >$D/stop 2>&1
echo $? >$D/stop.exit
bash "$Q/scripts/uik.sh" >$D/uik.log 2>&1
echo $? >$D/uik.exit
bash "$Q/scripts/callbacks.sh" >$D/callbacks 2>&1
echo $? >$D/callbacks.exit
(export PATH=$HOME/.nvm/versions/node/v24.14.1/bin:$PATH
 cd UIK && node -v |grep '^v24\.' && python3.12 -B Conformance/continuity/check.py && node Conformance/continuity/run.cjs > "$D/approval.json") > "$D/approval.log" 2>&1
echo $? > "$D/approval.exit"
bash "$Q/scripts/recovery.sh" >$D/recovery 2>&1
echo $? >$D/recovery.exit
bash "$Q/scripts/journal.sh" >$D/journal 2>&1
echo $? >$D/journal.exit
bash "$Q/scripts/corrected.sh" >$D/corrected 2>&1
echo $? >$D/corrected.exit
"$PY" "$Q/scripts/report.py" "$D" "$D/report"
rc=$?
if [[ "$rc" = 2 && -f "$D/report/qualification.json" ]];then
  "$PY" "$Q/scripts/supplement.py" "$D" "$D/report" || exit 1
  "$PY" "$Q/scripts/validate.py" "$D/report" || exit 1
  cd "$D" || exit 1
  rm -rf "$D/src" "$D/db" "$D/positive" "$D/negative" "$D/faults" "$D/uik" "$D/eff2" "$D/fixed" "$D/reviewed" "$D/authority"
  echo "Retained $D/report"
fi
exit "$rc"
