'use strict';
// G04.1: research-only evidence lookup, not production admission.
const anchor={
  "checkpoint": "1286d7a774e597353e412607ab8a23495b6c9244",
  "manifest": "g035-consolidated-capability-boundary.json",
  "blob": "f42a63c39a23ef10712a4652cf2395bce9770c7e"
};
const ownership={
  "runtime": [
    "G04.1",
    "G04.6"
  ],
  "grammar_admission": [
    "G04.1",
    "G04.3"
  ],
  "rewrite_semantics": [
    "G04.3"
  ],
  "compatibility_fixtures": [
    "G04.3",
    "G04.6"
  ],
  "reachable_relation": [
    "G04.2",
    "G04.4"
  ],
  "match_and_morphism": [
    "G04.2",
    "G04.3"
  ],
  "creator_comatch": [
    "G04.3"
  ],
  "algebraic_guard": [
    "G04.3"
  ],
  "property_proofs": [
    "G04.4"
  ],
  "temporal_ctl": [
    "G04.5"
  ],
  "temporal_ltl": [
    "G04.5"
  ],
  "raw_boolean": [
    "G04.5",
    "G04.6"
  ],
  "fairness": [
    "G04.5"
  ],
  "cli": [
    "G04.4",
    "G04.6"
  ],
  "product_api": [
    "G04.5",
    "G04.6"
  ],
  "production_adapter": [
    "G04.6",
    "G04.7"
  ]
};
function stable(v){if(v===null||typeof v==="string"||typeof v==="boolean"||typeof v==="number"&&Number.isFinite(v))return JSON.stringify(v);if(Array.isArray(v))return "["+v.map(stable).join(",")+"]";if(typeof v==="object"&&Object.getPrototypeOf(v)===Object.prototype)return "{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+stable(v[k])).join(",")+"}";throw Error("non-JSON value");}
function build(manifest,anchor,ownership){
 if(manifest.schema!=="G03.5-cross-version-capability-boundary-v1"||manifest.status!=="PASS_SCOPED_HISTORICAL_MODERN_QUALIFICATION_WITH_EXCLUSIONS"||manifest.authorizes_new_execution!==false||manifest.production!==false||manifest.mdp_hold!=="UNCHANGED")throw Error("source authority boundary");
 const rows=manifest.capabilities,names=rows.map(r=>r.capability);
 if(names.length!==16||new Set(names).size!==16||stable([...names].sort())!==stable(Object.keys(ownership).sort()))throw Error("capability coverage");
 if(!manifest.scopes.historical||!manifest.scopes.modern||manifest.scopes.authorizes_new_execution!==false)throw Error("scope boundary");
 const out={schema:"G04.1-research-inventory-contract-v1",anchor,authorizes_new_execution:false,production:false,mdp_hold:"UNCHANGED",purpose:"RESEARCH_INVENTORY_CITATION",scopes:manifest.scopes,rows:rows.map(r=>({capability:r.capability,historical:r.historical,modern:r.modern,obligation:r.obligation,prospective_work:ownership[r.capability]})),input_pins:{...manifest.report_and_result_pins,...manifest.exact_input_pins}};
 if(Object.keys(out.input_pins).length!==18)throw Error("pin coverage");
 return JSON.parse(stable(out));
}
function review(contract,q){
 const denied=reason=>({disposition:"REJECTED",reason,may_cite_inventory:false,authorizes_new_execution:false,production:false,mdp_hold:"UNCHANGED"});
 try{
 if(contract.schema!=="G04.1-research-inventory-contract-v1"||contract.authorizes_new_execution!==false||contract.production!==false||contract.mdp_hold!=="UNCHANGED"||contract.scopes.authorizes_new_execution!==false)return denied("CONTRACT_BOUNDARY");
 if(!q||Object.getPrototypeOf(q)!==Object.prototype||stable(Object.keys(q).sort())!==stable(["anchor","capability","profile","purpose","recorded_disposition","scope"].sort()))return denied("REQUEST_SHAPE");
 if(q.purpose!=="RESEARCH_INVENTORY_CITATION")return denied("PURPOSE_OUTSIDE_GATE");
 if(stable(q.anchor)!==stable(contract.anchor))return denied("ANCHOR_MISMATCH");
 if(!["historical","modern"].includes(q.profile))return denied("UNKNOWN_PROFILE");
 if(stable(q.scope)!==stable(contract.scopes[q.profile]))return denied("SCOPE_MISMATCH");
 const r=contract.rows.find(x=>x.capability===q.capability);
 if(!r)return denied("UNKNOWN_CAPABILITY");
 if(q.recorded_disposition!==r[q.profile])return denied("DISPOSITION_MISMATCH");
 return {disposition:"RESEARCH_RECORD_ONLY",may_cite_inventory:true,authorizes_new_execution:false,production:false,mdp_hold:"UNCHANGED",capability:r.capability,profile:q.profile,recorded_disposition:r[q.profile],obligation:r.obligation,anchor:contract.anchor,scope:contract.scopes[q.profile]};
 }catch{return denied("MALFORMED_REQUEST");}
}
function exercise(contract,manifest,anchor,ownership){
 const copy=x=>JSON.parse(JSON.stringify(x));
 const base=(capability,profile)=>({purpose:"RESEARCH_INVENTORY_CITATION",anchor:copy(contract.anchor),capability,profile,scope:copy(contract.scopes[profile]),recorded_disposition:manifest.capabilities.find(r=>r.capability===capability)[profile]});
 const valid=[];
 for(const r of manifest.capabilities)for(const p of ["historical","modern"]){const q=base(r.capability,p),a=review(contract,q);if(a.disposition!=="RESEARCH_RECORD_ONLY"||a.may_cite_inventory!==true||a.authorizes_new_execution!==false||a.production!==false||a.mdp_hold!=="UNCHANGED"||a.recorded_disposition!==r[p]||a.obligation!==r.obligation)throw Error("exact record rejected or promoted "+r.capability+"/"+p);valid.push(r.capability+"/"+p);}
 const cases=[
 ["execution request","PURPOSE_OUTSIDE_GATE",q=>q.purpose="EXECUTE_NATIVE"],
 ["production request","PURPOSE_OUTSIDE_GATE",q=>q.purpose="ADMIT_PRODUCTION"],
 ["reference as native proof","PURPOSE_OUTSIDE_GATE",q=>q.purpose="CERTIFY_NATIVE_RESULT"],
 ["wrong source commit","ANCHOR_MISMATCH",q=>q.anchor.checkpoint="other"],
 ["wrong manifest identity","ANCHOR_MISMATCH",q=>q.anchor.blob="0".repeat(40)],
 ["unknown profile","UNKNOWN_PROFILE",q=>q.profile="latest"],
 ["cross-profile substitution","SCOPE_MISMATCH",q=>q.scope=copy(contract.scopes.historical)],
 ["binary substitution","SCOPE_MISMATCH",q=>q.scope.binary_sha256="0".repeat(64)],
 ["grammar substitution","SCOPE_MISMATCH",q=>q.scope.grammar_sha256="0".repeat(64)],
 ["historical runtime substitution","SCOPE_MISMATCH",q=>{Object.assign(q,base("runtime","historical"));q.scope.java_version="22";}],
 ["invented modern runtime field","SCOPE_MISMATCH",q=>q.scope.java_version="22"],
 ["missing scope field","SCOPE_MISMATCH",q=>delete q.scope.binary_sha256],
 ["extra scope field","SCOPE_MISMATCH",q=>q.scope.unspecified_semantics=true],
 ["unknown capability","UNKNOWN_CAPABILITY",q=>q.capability="arbitrary_rule"],
 ["forged approval flag","REQUEST_SHAPE",q=>q.authorizes_new_execution=true],
 ["missing purpose","REQUEST_SHAPE",q=>delete q.purpose],
 ["native fairness promotion","DISPOSITION_MISMATCH",q=>{q.capability="fairness";q.recorded_disposition="SCOPED_NATIVE_FAIRNESS";}],
 ["raw equivalence promotion","DISPOSITION_MISMATCH",q=>{q.capability="raw_boolean";q.recorded_disposition="ALL_OPERATORS_QUALIFIED";}],
 ["full historical-modern equivalence promotion","DISPOSITION_MISMATCH",q=>{q.capability="reachable_relation";q.recorded_disposition="FULL_EQUIVALENCE";}],
 ["production status promotion","DISPOSITION_MISMATCH",q=>{q.capability="production_adapter";q.recorded_disposition="AUTHORIZED";}],
 ["historical source-only risk promotion","DISPOSITION_MISMATCH",q=>{Object.assign(q,base("product_api","historical"));q.recorded_disposition="GENERAL_NATIVE_API_QUALIFIED";}]
 ];
 const negative=cases.map(([name,expected,mut])=>{let q=base("runtime","modern");mut(q);let a=review(contract,q);if(a.disposition!=="REJECTED"||a.reason!==expected||a.may_cite_inventory!==false||a.authorizes_new_execution!==false||a.production!==false||a.mdp_hold!=="UNCHANGED")throw Error("control failed "+name);return {name,expected,actual:a.reason,rejected:true};});
 for(const [name,mut] of [["contract-level execution promotion",c=>c.authorizes_new_execution=true],["scope-level execution promotion",c=>c.scopes.authorizes_new_execution=true],["MDP resumption",c=>c.mdp_hold="RESUMED"]]){const altered=copy(contract);mut(altered);const a=review(altered,base("runtime","modern"));if(a.reason!=="CONTRACT_BOUNDARY"||a.authorizes_new_execution!==false)throw Error(name);negative.push({name,expected:"CONTRACT_BOUNDARY",actual:a.reason,rejected:true});}
 for(const [name,expected,mut] of [["source execution promotion","source authority boundary",s=>s.authorizes_new_execution=true],["missing capability","capability coverage",s=>s.capabilities.pop()],["duplicate capability","capability coverage",s=>s.capabilities[1]=s.capabilities[0]],["missing input pin","pin coverage",s=>delete s.exact_input_pins["modern-reachable-actions.tsv"]],["source scope escalation","scope boundary",s=>s.scopes.authorizes_new_execution=true]]){const s=copy(manifest);mut(s);let actual="NOT_REJECTED";try{build(s,anchor,ownership);}catch(e){actual=e.message;}if(actual!==expected)throw Error("build control failed "+name);negative.push({name,expected,actual,rejected:true});}
 return {valid_records:valid,negative_controls:negative};
}
if(require.main===module){
 const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
 const read=name=>fs.readFileSync(path.join(__dirname,name));
 const gitBlob=bytes=>crypto.createHash('sha1').update(Buffer.from('blob '+bytes.length+'\0')).update(bytes).digest('hex');
 const verify=(name,expected)=>{const bytes=read(name);if(gitBlob(bytes)!==expected)throw Error('blob mismatch: '+name);return bytes;};
 const manifest=JSON.parse(verify(anchor.manifest,anchor.blob).toString('utf8'));
 const contract=build(manifest,anchor,ownership);
 for(const [name,sha] of Object.entries(contract.input_pins))verify(name,sha);
 console.log(JSON.stringify({contract,tests:exercise(contract,manifest,anchor,ownership)},null,2));
}
module.exports={build,review,exercise,anchor,ownership};
