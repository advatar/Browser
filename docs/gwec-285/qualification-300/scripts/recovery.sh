set -eu
export PATH="$HOME/.nvm/versions/node/v24.14.1/bin:$PATH"
node -v |grep '^v24\.'
cd UIK/Conformance/continuity
node stop.test.mjs
for name in recovery distributed;do
  python3.12 "$name.py" >"$D/$name.json"
  diff -q "$name.json" "$D/$name.json"
done
