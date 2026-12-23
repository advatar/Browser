set -eu
export SURREAL_BIN=$D/db/surreal AUCTOR_CURRENT_LEASE_WORKDIR=$D/$1
export AUCTOR_CURRENT_LEASE_DECIDE_BINARY=$(find "$PWD/Decide-new/target/release" -type f -perm -100 -name 'evolution-*'|head -1)
export AUCTOR_FEED_HOST_ACTION_BINARY=$(find "$PWD/${GWEC_HOST_VARIANT:-Action-new}/target/release" -type f -perm -100 -name 'feed_host-*'|head -1)
test -x "$AUCTOR_CURRENT_LEASE_DECIDE_BINARY" && test -x "$AUCTOR_FEED_HOST_ACTION_BINARY" || exit 3
export CAUSAL_OUTCOME_OBSERVER=$PWD/Causal-new/prototype/outcome_observer.py CAUSAL_OUTCOME_PYTHON=$PY
export GWEC_MCP_SESSION=$2 SWIFTPM_ISOLATION=--disable-automatic-resolution
export AUCTOR_FEED_CASES=mcp_control,mcp_initialized,mcp_tools_list,mcp_tools_call,mcp_terminate
if [[ $1 = faults ]];then export AUCTOR_FEED_CASES=mcp_cancel_checkpoint,mcp_replace_checkpoint,mcp_cancel_recheck,mcp_replace_recheck GWEC_MCP_SESSION=0;fi
if [[ $2 = 0 ]];then export AUCTOR_FEED_CASES=mcp_lost_reply,mcp_revoke,mcp_gap,mcp_binding,mcp_expiry,mcp_drift,mcp_outage;fi
cd Auctor-pin
trap 'if [[ -d "$AUCTOR_CURRENT_LEASE_WORKDIR/feed-mcp_control" ]];then touch "$AUCTOR_CURRENT_LEASE_WORKDIR/feed-mcp_control/stop-receiver";fi' EXIT
"$PY" scripts/qualify-current-authority.py
