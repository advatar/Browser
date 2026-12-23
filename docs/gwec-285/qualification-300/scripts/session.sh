set -eu
export SURREAL_BIN=$D/db/surreal AUCTOR_CURRENT_LEASE_WORKDIR=$D/$1
AUCTOR_CURRENT_LEASE_DECIDE_BINARY=$("$PY" -B "$Q/scripts/select_host.py" "$PWD/Decide-new/target/release" evolution)
AUCTOR_FEED_HOST_ACTION_BINARY=$("$PY" -B "$Q/scripts/select_host.py" "$PWD/${GWEC_HOST_VARIANT:-Action-new}/target/release" feed_host)
export AUCTOR_CURRENT_LEASE_DECIDE_BINARY AUCTOR_FEED_HOST_ACTION_BINARY
test -x "$AUCTOR_CURRENT_LEASE_DECIDE_BINARY" && test -x "$AUCTOR_FEED_HOST_ACTION_BINARY" || exit 3
export CAUSAL_OUTCOME_OBSERVER=$PWD/Causal-new/prototype/outcome_observer.py CAUSAL_OUTCOME_PYTHON=$PY
export GWEC_MCP_SESSION=$2 SWIFTPM_ISOLATION=--disable-automatic-resolution
export AUCTOR_FEED_CASES=mcp_control,mcp_initialized,mcp_tools_list,mcp_tools_call,mcp_terminate
if [[ $1 = faults ]];then export AUCTOR_FEED_CASES=mcp_cancel_checkpoint,mcp_replace_checkpoint,mcp_cancel_recheck,mcp_replace_recheck GWEC_MCP_SESSION=0;fi
if [[ $2 = 0 ]];then export AUCTOR_FEED_CASES=mcp_lost_reply,mcp_revoke,mcp_gap,mcp_binding,mcp_expiry,mcp_drift,mcp_outage;fi
cd Auctor-pin
finish_session() {
    local rc=$?
    trap - EXIT
    "$PY" -B "$Q/scripts/drain.py" "$AUCTOR_CURRENT_LEASE_WORKDIR" >"$AUCTOR_CURRENT_LEASE_WORKDIR.cleanup" || exit 4
    exit "$rc"
}
trap finish_session EXIT
"$PY" scripts/qualify-current-authority.py
