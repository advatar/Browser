set -eu
export PATH=$HOME/.rustup/toolchains/1.100.1-aarch64-apple-darwin/bin:$PATH
cd Action-new
test ! -e tests/gwec300.rs
cp "$Q/scripts/gwec300.rs" tests/gwec300.rs
trap 'rm -f tests/gwec300.rs' EXIT
cargo test --locked --offline --release --test gwec300 --no-run
/usr/bin/time -l cargo test --locked --offline --release --test gwec300 -- --test-threads=1 --nocapture
