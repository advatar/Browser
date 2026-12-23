#!/bin/bash
# Keep the authority profiles separate. All private roots are allocated by the runners.
set -eu -o pipefail
umask 077
export PYTHONDONTWRITEBYTECODE=1
q=$(cd "$(dirname "$0")" && pwd)
base=$(cd "${1:?Advatar parent}" && pwd)
campaign=$(mktemp -d /private/tmp/gwec-campaign.XXXXXXXX)
echo "$campaign"
set +e
bash "$q/run.sh" "$base" >"$campaign/main.log" 2>&1
rc=$?
main=$(head -1 "$campaign/main.log")
bash "$q/enrollment.sh" "$base" >"$campaign/enroll.log" 2>&1
ec=$?
owner=$(head -1 "$campaign/enroll.log")
set -e
if [[ "$owner" == /private/tmp/gwec-enrollment.* && -x "$owner/db/surreal" ]]; then
    restart_code=0
    python3.12 "$q/revoked.py" "$base/Auctor" "$owner/db/surreal" >"$campaign/restart.log" 2>&1 || restart_code=$?
    python3.12 "$q/profile_report.py" "$owner" "$campaign/restart.log" "$ec" "$restart_code" >"$campaign/profiles.json"
    python3.12 - "$owner" <<'PY'
import shutil,sys
from pathlib import Path
root=Path(sys.argv[1])
if root.parent!=Path('/private/tmp') or root.is_symlink() or not root.name.startswith('gwec-enrollment.'):
    raise ValueError('unsafe scratch directory')
for name in ('authority','db','Auctor-pin','Action-reviewed','Decide-new'):
    if (root/name).is_dir():shutil.rmtree(root/name)
PY
fi
if [[ "$rc" != 2 || ! -f "$main/report/qualification.json" || ! -f "$campaign/profiles.json" ]];then
    printf 'Collection incomplete. Inspect %s and %s\n' "$campaign" "$main"
    exit 1
fi
printf 'Primary evidence %s/report\nSeparate authority results %s/profiles.json\n' "$main" "$campaign"
python3.12 "$q/validate.py" "$main/report"
exit 2
