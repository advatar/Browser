import { readFileSync } from 'node:fs';
import { compareProfiles } from './compare-profiles.mjs';
function runTests(compareProfiles, a, b) {
  let passed=0;
  const check=(v,msg)=>{if(!v)throw new Error(msg);passed++};
  const mutate=(f)=>{const x=JSON.parse(JSON.stringify(b));f(x);return compareProfiles(a,x)};
  const actual=compareProfiles(a,b);
  check(actual.invalid_fields.length===0,"published fields");
  check(actual.source_pins_equal===true,"published pins");
  check(actual.reported_functional_fields_equal===true,"published functional fields");
  check(actual.executable_digests_equal===false,"published executable drift");
  check(actual.log_digests_equal===false,"published log drift");
  check(actual.differing_paths.length===6,"published difference count");
  check(mutate(x=>delete x.enrollment.artifacts.ACTION).executable_digests_equal===null,"missing artifact");
  check(mutate(x=>x.enrollment.targets.control.mutations=2).reported_functional_fields_equal===false,"changed count");
  check(mutate(x=>x.enrollment.revisions.Action="0".repeat(40)).source_pins_equal===false,"changed source");
  check(mutate(x=>delete x.restart).invalid_fields.includes("second:restart.Auctor"),"missing restart");
  check(mutate(x=>x.enrollment.artifacts.ACTION="invalid").invalid_fields.length===1,"malformed digest");
  check(mutate(x=>x.enrollment.checks.owner=1).invalid_fields.length===1,"wrong type");
  check(mutate(x=>x.release_eligible=true).release_eligible===false,"no release upgrade");
  check(compareProfiles(a,a).independent_reproduction===false,"same report not independent");
  check(mutate(x=>x.enrollment.targets.control.target_sha="sha256:"+"a".repeat(64)).reported_functional_fields_equal===false,"changed target digest");
  check(mutate(x=>x.extra={note:"new"}).differing_paths.includes("/extra"),"extra field retained");
  check(compareProfiles(a,null).source_pins_equal===null,"absent report");
  return {passed,failed:0,actual};
}
const read = p => JSON.parse(readFileSync(new URL(p, import.meta.url), 'utf8'));
console.log(JSON.stringify(runTests(compareProfiles, read('../results/301/profiles.json'), read('../results/301/final/profiles.json')), null, 2));
