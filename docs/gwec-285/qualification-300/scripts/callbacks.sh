set -eu -o pipefail
export PATH=$HOME/.rustup/toolchains/1.100.1-aarch64-apple-darwin/bin:$PATH
export GWEC_HOST_VARIANT=FaultAction
uik=$PWD/UIK/Conformance/continuity
mkdir "$GWEC_HOST_VARIANT"
git -C "$BASE/Action" archive "$(jq -r .Action "$Q/revisions.json")"|tar xf - -C "$GWEC_HOST_VARIANT"
"$PY" "$uik/inject_callbacks.py" "$GWEC_HOST_VARIANT"
(cd "$GWEC_HOST_VARIANT" && cargo test --offline --locked --release --test feed_host --no-run)
bash "$Q/scripts/session.sh" faults 1
