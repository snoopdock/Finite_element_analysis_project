/* Research-only exact evidence classifier; not an operational admission gate. */
"use strict";
const fs=require("node:fs"),path=require("node:path");
function classifyEvidence(m,q){
 const out=(classification,reason,record)=>({classification,reason,...(record?{record_id:record.id,profile:record.profile,recorded_verdict:record.verdict}:{}),authorizes_new_execution:false});
 if(!q||typeof q!=="object"||!q.scope||Object.keys(m.scope).some(k=>q.scope[k]!==m.scope[k]))return out("OUT_OF_SCOPE","exact qualified input/runtime/model scope required");
 if(typeof q.formula!=="string"||typeof q.id!=="string"||typeof q.logic!=="string"||typeof q.profile!=="string")return out("OUT_OF_SCOPE","exact formula and profile identity required");
 if(q.route==="MODEL_CHECKER_LTL")return out("UNQUALIFIED_CONFIRMED_DEFECT","historical LTL CLI parser and result omission defect");
 if(q.logic==="CTL"&&q.route!=="REFERENCE"&&/(->|<-)/.test(q.formula))return out("UNQUALIFIED_CONFIRMED_DEFECT","historical raw CTL Boolean operators; no silent rewrite");
 if(q.route==="MODEL_CHECKER_CTL"){const r=m.records.find(r=>r.id==="CTL-01"&&r.profile==="N");return q.id===r.id&&q.logic===r.logic&&q.formula===r.formula&&q.profile===r.profile?out("DIAGNOSTIC_ONLY","single successful historical CLI control",r):out("OUT_OF_SCOPE","general CTL CLI not qualified")}
 const r=[...m.records,m.extra_diagnostic].find(r=>r.id===q.id&&r.profile===q.profile&&r.formula===q.formula&&r.logic===q.logic);
 if(!r)return out("OUT_OF_SCOPE","no exact recorded formula/profile cell");
 if(q.route==="REFERENCE"&&r.qualification!=="NATIVE_DIAGNOSTIC_ONLY")return out("REFERENCE_ONLY","mathematical reference result, not a new native verdict",r);
 if(r.qualification==="REFERENCE_ONLY")return out("NOT_NATIVE_QUALIFIED","reference-only cell, including fairness overlays",r);
 if(q.route==="CTL_MARKER_N"&&r.logic==="CTL"&&r.profile==="N"&&r.qualification==="NATIVE_SCOPED")return out("NATIVE_SCOPED_EVIDENCE","exact historical native CTL cell",r);
 if(q.route==="LTL_STRATEGY_T"&&r.logic==="LTL"&&r.profile==="T")return out(r.qualification==="NATIVE_DIAGNOSTIC_ONLY"?"DIAGNOSTIC_ONLY":"NATIVE_SCOPED_EVIDENCE","exact historical LTL strategy evidence",r);
 return out("OUT_OF_SCOPE","route/profile correspondence not qualified");
}
function policyTests(m){
 const checks=[];function test(name,q,want){const a=classifyEvidence(m,q);if(a.classification!==want||a.authorizes_new_execution!==false)throw Error(name+": "+JSON.stringify(a));checks.push({name,expected:want,observed:a.classification})}
 const q=(r,route)=>({id:r.id,formula:r.formula,logic:r.logic,profile:r.profile,route,scope:{...m.scope}});
 for(const r of m.records){test("reference "+r.id+"/"+r.profile,q(r,"REFERENCE"),"REFERENCE_ONLY");test("native "+r.id+"/"+r.profile,q(r,r.logic==="CTL"?"CTL_MARKER_N":"LTL_STRATEGY_T"),r.qualification==="NATIVE_SCOPED"?"NATIVE_SCOPED_EVIDENCE":"NOT_NATIVE_QUALIFIED")}
 const c=m.records.find(r=>r.id==="CTL-01"&&r.profile==="N"),l=m.records.find(r=>r.id==="LTL-01"&&r.profile==="T"),a=q(c,"CTL_MARKER_N"),b=q(l,"LTL_STRATEGY_T");
 test("additional completion diagnostic",q(m.extra_diagnostic,"LTL_STRATEGY_T"),"DIAGNOSTIC_ONLY");
 test("diagnostic cannot masquerade as frozen LTL-06",{...q(m.extra_diagnostic,"LTL_STRATEGY_T"),id:"LTL-06"},"OUT_OF_SCOPE");
 test("single CTL CLI control",{...a,route:"MODEL_CHECKER_CTL"},"DIAGNOSTIC_ONLY");
 test("general CTL CLI blocked",{...q(m.records.find(r=>r.id==="CTL-03"&&r.profile==="N"),"MODEL_CHECKER_CTL")},"OUT_OF_SCOPE");
 test("historical LTL CLI blocked",{...b,route:"MODEL_CHECKER_LTL"},"UNQUALIFIED_CONFIRMED_DEFECT");
 test("raw CTL implication blocked",{...a,formula:"false -> false"},"UNQUALIFIED_CONFIRMED_DEFECT");
 test("raw CTL reverse implication blocked",{...a,formula:"false <- true"},"UNQUALIFIED_CONFIRMED_DEFECT");
 test("raw CTL equivalence blocked",{...a,formula:"true <-> false"},"UNQUALIFIED_CONFIRMED_DEFECT");
 test("no formula alias or normalization",{...a,formula:"AG  !twoLeaders"},"OUT_OF_SCOPE");
 test("wrong logic",{...a,logic:"LTL"},"OUT_OF_SCOPE");
 test("wrong route",{...a,route:"LTL_STRATEGY_T"},"OUT_OF_SCOPE");
 test("untested generator",{...b,route:"GENERATOR_LTL"},"OUT_OF_SCOPE");
 test("unknown formula",{...b,id:"LTL-99",formula:"G true"},"OUT_OF_SCOPE");
 test("missing profile",{...a,profile:undefined},"OUT_OF_SCOPE");
 test("missing scope",{...a,scope:undefined},"OUT_OF_SCOPE");
 for(const [k,v] of Object.entries({grammar_sha256:"different",binary_sha256:"different",reference_relation_blob:"different",start_graph:"start-3",algebra:"TERM",check_dangling:false,check_isomorphism:false,collapse:false,java_version:"21",gts_mode:"ON_THE_FLY"}))test("scope mismatch "+k,{...a,scope:{...a.scope,[k]:v}},"OUT_OF_SCOPE");
 return {status:"PASS_RESEARCH_EVIDENCE_CLASSIFIER",cases:checks.length,checks};
}
if(require.main===module){const m=JSON.parse(fs.readFileSync(path.join(__dirname,"g024e-capability-boundary.json"),"utf8"));console.log(JSON.stringify(policyTests(m),null,2));}
module.exports={classifyEvidence,policyTests};
