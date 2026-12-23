#!/bin/bash
# Independent profile for the signed-consent tests in Auctor #242.
set -eu -o pipefail
umask 077
export Q=$(cd "$(dirname "$0")/.." && pwd)
export BASE=$(cd "${1:?checkout parent}" && pwd)
export PRE=${PRE:-$BASE/gwec-222-20261219T0353Z}
export PY=${PY:-$PRE/py/bin/python}
export D=$(mktemp -d /private/tmp/gwec-enrollment.XXXXXXXX)
echo "$D"
cd "$D"
test "$(shasum -a256 "$PRE/db.tgz"|cut -d' ' -f1)" = a5cd2def542cad710581c5ca6f03f0c67fc640e96c790b10ae850ed781d5b39c
mkdir db Action-reviewed Decide-new
tar xf "$PRE/db.tgz" -C db
git clone -q --local --no-checkout "$BASE/Auctor" Auctor-pin
git -C Auctor-pin checkout -q --detach 755bd033a999c82b24a7b8b60fbeab05c31d4368
git -C "$BASE/Action" archive e743d949a44ca187ce4a610fbe670449d6c162cf|tar xf - -C Action-reviewed
git -C "$BASE/Decide" archive 6ec10c01d04d735d5c7911853f7d8048a76b1959|tar xf - -C Decide-new
export PATH="$HOME/.rustup/toolchains/1.100.1-aarch64-apple-darwin/bin:$PATH"
(cd Auctor-pin && swift test --jobs 3 --disable-automatic-resolution --filter ActionLeaseBarrierTests) >barrier.log 2>&1 &
swiftpid=$!
(cd Decide-new && cargo test --offline --locked --release --test evolution --features principal-facts-http --no-run -j 3) >consumer.log 2>&1 &
rustpid=$!
wait "$rustpid"
wait "$swiftpid"
grep -F 'Executed 2 tests, with 0 failures' barrier.log
bash "$Q/scripts/authority.sh" >authority.log 2>&1
