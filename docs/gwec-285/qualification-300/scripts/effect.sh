#!/bin/bash
# Local Effect gate for the frozen Browser #300 revision.
set -eu -o pipefail
umask 077
here=$(cd "$(dirname "$0")" && pwd)
src=$1
output=$2
mkdir "$output"
output=$(cd "$output" && pwd)
reporter=$(command -v python3.12 || command -v python3)
pin=$("$reporter" -c 'import json,sys; print(json.load(open(sys.argv[1]))["sourceRevision"])' "$here/pin.json")
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export PATH="$HOME/.rustup/toolchains/1.99.1-aarch64-apple-darwin/bin:$PATH"
mkdir "$output/evidence"
log="$output/evidence/effect.log"
bundle="$output/evidence/effect"
set +e
(
  set -e
  git clone --quiet --local --no-checkout "$src" "$tmp/Effect"
  cd "$tmp/Effect"
  git checkout --quiet --detach "$pin"
  test "$(git rev-parse HEAD)" = "$pin"
  test "$(rustc -V|cut -d' ' -f2)" = 1.99.1
  PYTHON=python3.12 EFFECT_GATE_EVIDENCE_DIR="$bundle" bash scripts/release-gate.sh
  echo
  echo "== Independent initialize and missing dimension examples"
  python3.12 "$here/examples.py"
  git diff --exit-code --quiet
) >"$log" 2>&1
rc=$?
set -e
"$reporter" "$here/gate.py" "$bundle" "$log" "$rc" "$output/EFFECT-RELEASE-GATE"
