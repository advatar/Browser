# Browser #294 local format gate · 21 December 2026

Base e35bf42ab19b63fb1bd2c675a608b4608f30719e. M5 Max arm64 macOS 27.3, Rust and Cargo 1.99.1, rustfmt 1.10.0. No CI, dependency or lock changes. These checks used a copy of the existing ignored workspace Cargo.lock, SHA-256 e50a6cf04ede93335d5f3de2f435e5e2884951204f259155e1a770ab0d301911.

The first formatting check exited 1 across five files. Running cargo fmt --all corrected only those files. The final check passed twice. The initial offline check and test attempts exited 101 because libp2p-core index data and arrayvec 0.4.12 were not cached, respectively. Retrying with the same lock and registry access passed.

```sh
export CARGO_BUILD_JOBS=2 RUST_TEST_THREADS=1
cargo fmt --all -- --check
cargo check --locked -p gui -p blockchain
cargo test --locked -p gui -p blockchain --lib -- agent_app_schedules::tests:: agent_apps::tests:: webview_automation::tests:: wallet::tests::
```

All three final commands exited zero. Blockchain passed three wallet tests. GUI passed seven app and schedule tests, 60 filtered out, no matching webview automation tests. No failures or ignores. Four GUI dead-code warnings and future incompatibility warnings for proc-macro-error2 and trie-db remain.

Only the formatting command is independently reproducible from a fresh checkout without a lockfile. cargo generate-lockfile exited 101 in a separate clean export due to withdrawn core2 0.4.0 through libipld-core. See #295. Hosted verification, audit and full workspace tests remain open. See #296 for the independent runtime frontend checkout failure.
