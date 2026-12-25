function compareProfiles(first, second) {
  // Diagnostic comparison only: reports are not independently authenticated here.
  const object = x => x !== null && typeof x === "object" && !Array.isArray(x);
  const get = (x, path) => path.split(".").reduce((v,k) => object(v) && Object.hasOwn(v,k) ? v[k] : undefined,x);
  const canonical = x => Array.isArray(x) ? x.map(canonical) : object(x) ? Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])) : x;
  const equal = (a,b) => JSON.stringify(canonical(a)) === JSON.stringify(canonical(b));
  const hex = n => x => typeof x === "string" && new RegExp("^[a-f0-9]{"+n+"}$").test(x);
  const digest = x => typeof x === "string" && /^sha256:[a-f0-9]{64}$/.test(x);
  const bool = x => typeof x === "boolean";
  const verdict = x => typeof x === "string" && ["PASS","NOT QUALIFIED","FAIL","BLOCKED","INDETERMINATE"].includes(x);
  const fields = [
    ...["Auctor","Decide","Action"].map(k=>["enrollment.revisions."+k,hex(40)]),
    ...["Auctor","DECIDE","ACTION"].map(k=>["enrollment.artifacts."+k,hex(64)]),
    ["enrollment.exit",Number.isInteger],["enrollment.verdict",verdict],
    ...["barriers","signed_enrollment","gap_restart","target_readback","owner"].map(k=>["enrollment.checks."+k,bool]),
    ...["control","revoke"].flatMap(k=>[
      ["enrollment.targets."+k+".mutations",x=>Number.isInteger(x)&&x>=0],
      ["enrollment.targets."+k+".target_sha",digest],
      ...["held","continued","denied","receipt"].map(f=>["enrollment.targets."+k+"."+f,bool])
    ]),
    ["restart.Auctor",hex(40)],["restart.verdict",verdict],
    ...["process","gap","tombstone"].map(k=>["restart.checks."+k,bool]),
    ...["restart","barriers","enrollment"].map(k=>["logs."+k,digest]),
    ["release_eligible",x=>x===false]
  ];
  const invalid = [];
  for (const [label,report] of [["first",first],["second",second]]) {
    for (const [path,check] of fields) if (!check(get(report,path))) invalid.push(label+":"+path);
  }
  const same = paths => invalid.length ? null : paths.every(p=>equal(get(first,p),get(second,p)));
  const differences = [];
  function walk(a,b,path) {
    if (object(a)&&object(b)) {
      for (const k of [...new Set([...Object.keys(a),...Object.keys(b)])].sort()) {
        walk(a[k],b[k],path+"/"+k.replaceAll("~","~0").replaceAll("/","~1"));
      }
    } else if (!equal(a,b)) differences.push(path);
  }
  walk(first,second,"");
  return {
    scope:"retained separate consent and restart reports; diagnostic only",
    invalid_fields:invalid,
    source_pins_equal:same(["enrollment.revisions","restart.Auctor"]),
    reported_functional_fields_equal:same(["enrollment.exit","enrollment.verdict","enrollment.checks","enrollment.targets","restart"]),
    executable_digests_equal:same(["enrollment.artifacts"]),
    log_digests_equal:same(["logs"]),
    differing_paths:differences,
    fresh_execution:false,
    independent_reproduction:false,
    release_eligible:false
  };
}
export { compareProfiles };
