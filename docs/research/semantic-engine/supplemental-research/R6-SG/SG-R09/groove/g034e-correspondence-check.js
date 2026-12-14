#!/usr/bin/env node
"use strict";
const fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto");
function consolidate(d){
const need=(v,msg)=>{if(!v)throw Error(msg)};
const m=d["g034a-temporal-contract.json"],c=d["g034b-reference-certificates.json"],s=d["g034b-reference-summary.json"],ctl=d["GROOVE-G03.4c-hosted-ctl-receipt.json"],ltl=d["GROOVE-G03.4d-hosted-ltl-receipt.json"],failed=d["GROOVE-G03.4d-C02-failed-comparison-and-review-receipt.json"];
need(m.cells.length===48&&new Set(m.cells.map(x=>x.formula_id+"|"+x.profile)).size===48,"contract denominator");
need(JSON.stringify(c.ctl)===JSON.stringify(s.ctl)&&JSON.stringify(c.ltl)===JSON.stringify(s.ltl),"reference summary");
need(c.ctl.length===56&&c.ltl.length===16,"reference coverage");need(ctl.status==="PASS_SCOPED_NATIVE_CTL_WITH_EXPLICIT_EQUIVALENCE_EXCLUSION"&&ctl.cells.length===54,"CTL admission");
need(ltl.status==="PASS_SCOPED_NATIVE_LTL_WITH_EXPLICIT_PRODUCT_API_EXCLUSIONS"&&ltl.cells.length===7&&ltl.native.verification_exit===0&&ltl.native.native_exit===0,"LTL admission");
need(failed.status==="FAILED_REFERENCE_COMPARISON"&&JSON.stringify(failed.post_hoc.cells)===JSON.stringify(ltl.cells),"retained failure/reproduction");
need(ctl.cells.filter(x=>!x.match).map(x=>x.id).join(",")==="B10-raw,B11-raw","raw exclusions");
need(ltl.native_negative_witnesses===5&&ltl.positive_closures===2&&ltl.terminal_diagnostic.accepting_lift===true,"witness gate");
const byFormula=new Map(m.formulas.map(f=>[f.id,f])),out=[];
for(const cell of m.cells){const f=byFormula.get(cell.formula_id);need(f,"formula identity");const rr=(f.logic==="CTL"?c.ctl:c.ltl).find(x=>x.id===f.id&&x.profile===cell.profile);need(rr,"reference cell");let native=null;
if(cell.native_candidate!=="REFERENCE_ONLY"){
if(f.logic==="CTL"){const n=ctl.cells.find(x=>x.id===f.id&&x.route===cell.profile);need(n&&n.match&&n.initial===rr.initial&&n.count===rr.count&&n.observed_set_blob===n.reference_set_blob,"CTL correspondence");native={route:cell.native_candidate,verdict:n.initial,set_blob:n.observed_set_blob,count:n.count}}
else{let n=ltl.cells.find(x=>x[0]===f.id);need(n&&cell.profile==="T"&&n[1]===rr.initial,"LTL correspondence");native={route:cell.native_candidate,verdict:n[1],complete_product_states:n[2],complete_support:n[3],accepting_sccs:n[4],witness_kind:n[1]?"CLOSED_PRODUCT":"NATIVE_PROJECTED_LASSO_WITH_ACCEPTING_LIFT"}}}
out.push({id:f.id,logic:f.logic,formula:f.text,profile:cell.profile,reference:{verdict:rr.initial,...(f.logic==="CTL"?{count:rr.count,set:rr.set}:{witness:rr.witness})},native,classification:native?"SCOPED_NATIVE_AND_REFERENCE":"REFERENCE_ONLY"})}
const total=out.length,native=out.filter(c=>c.native).length,ctln=out.filter(c=>c.native&&c.logic==="CTL").length,ltln=out.filter(c=>c.native&&c.logic==="LTL").length;
need(total===48&&native===17&&ctln===12&&ltln===5,"native denominator");need(out.filter(c=>c.profile.startsWith("WF")).every(c=>!c.native&&!c.reference.verdict),"fair reference scope");
const diag={native_ctl_probes:ctl.cells.filter(c=>c.id.startsWith("DX-")).length,native_atoms:ctl.cells.filter(c=>c.id.startsWith("ATOM-")).length,raw_boolean:ctl.cells.filter(c=>c.id.endsWith("-raw")).length,safe_boolean:ctl.cells.filter(c=>c.id.endsWith("-safe")).length,native_ltl_diagnostics:ltl.cells.filter(c=>c[0].startsWith("DX-")).length};
need(JSON.stringify(diag)===JSON.stringify({native_ctl_probes:12,native_atoms:6,raw_boolean:12,safe_boolean:12,native_ltl_diagnostics:2}),"diagnostic denominator");
return {schema:"G03.4e-temporal-evidence-boundary-v1",status:"PASS_SCOPED_TEMPORAL_CORRESPONDENCE",scope:m.baseline,counts:{primary:48,reference:48,native:17,native_ctl:12,native_ltl:5,reference_only:31},diagnostics:diag,raw_boolean_excluded:["B10-raw","B11-raw","raw EQUIV operator"],cells:out,restrictions:["No arbitrary formula equivalence or native promotion","A_RAW actual GTS and T explicit CTL facade distinct","LTL direct closed GTS T only","N_RAW/N_TOTAL and WF1_CLASS reference-only","Derived deadlock atoms reference-only","Raw CTL equivalence excluded","Custom bounded ModelChecker result not a closed-model verdict","ModelChecker -ltl unsupported; Generator temporal goal rejected","Native guard labels not generally lossless; scoped parser only","ProductTransition equals/hash unsuitable for semantic identity","Null API failures verified; explicit completion tag mandatory","Preserve raw append multiplicity and semantic support separately","Native projected lasso needs independently verified accepting lift","No on-the-fly/GUI or generalized translator qualification"],authorizes_new_execution:false}
}
const pins={"g034a-temporal-contract.json":"277b6d43dc660fb46e1abfe83c5d3b787f5fc392","g034b-reference-certificates.json":"ba155ce4f592ae75b1a167a000091401002002be","g034b-reference-summary.json":"2f957c022c29b332b880dbac98f1a9df37bf9b93","GROOVE-G03.4c-hosted-ctl-receipt.json":"374b979a56c2d88355417fbde7f285168682bae2","GROOVE-G03.4d-hosted-ltl-receipt.json":"a094c5df6628a8e03ea46aaf40bd36c48b076c8c","GROOVE-G03.4d-C02-failed-comparison-and-review-receipt.json":"7d239d8232069a8e665b6f72be3f05edb5a1b87a"};
if(require.main===module){let d={};for(const [p,h] of Object.entries(pins)){const b=fs.readFileSync(path.join(process.argv[2]||__dirname,p));if(crypto.createHash("sha1").update("blob "+b.length+"\0").update(b).digest("hex")!==h)throw Error("pin "+p);d[p]=JSON.parse(b)}console.log(JSON.stringify(consolidate(d),null,2))}
module.exports={consolidate};
