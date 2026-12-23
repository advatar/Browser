set -eu -o pipefail
tmp=$(mktemp -d "$HOME/GWEC-verifier.XXXXXXXX")
trap 'rm -rf "$tmp"' EXIT
(cd Kline && tar --exclude=.build -cf - Packages scripts) | tar xf - -C "$tmp"
cd "$tmp"
bash scripts/deployment/qualify_migration.sh
