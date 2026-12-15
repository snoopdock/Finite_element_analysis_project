'use strict';
// G05.6 replay and deliberately reached residual discriminators; not a production scheduler.
function need(x,m){if(!x)throw Error(m)}
function instantiate(src,extra=""){const module={exports:{}};new Function("module","require",src+"\n"+extra)(module,{main:null});return module.exports}
function exercise(schema,coordinate,graph,closureProducer,closureChecker,ctl,ledger,raw,u){
 const replay=ledger.exercise(schema,coordinate,graph,closureProducer,closureChecker,ctl,raw,u);
 need(replay.outcomes.length===23&&replay.negative.length===7&&replay.negative.every(x=>x.rejected&&x.expected===x.actual),"prior suite replay");
 const ctx=schema.load(raw),req=k=>schema.admit(ctx,u.canonical(schema.makeRequest(ctx,"modern",k))),cr=req("verify_finite_reachable_relation"),tr=req("evaluate_frozen_ctl_cell"),snap=schema.buildSnapshot(ctx,"modern"),cf=schema.inspectEvidence(ctx,cr,u.canonical(schema.sealEvidence(cr,snap))),tf=schema.inspectEvidence(ctx,tr,u.canonical(schema.sealEvidence(tr,snap)));
 const closure=closureProducer(cr,cf.snapshot_digest,16,"fixture-modern-16",coordinate),input=ctl.prepare(tr,cr,tf,cf,closure,"fixture-modern-16",16,closureChecker,graph,new Map(),u);
 const budget={wire_bytes:2000000,automatic_retries:0},g=ledger.gate(input,u,ctl.verify);
 g.start("fixture-old","REFERENCE_ONLY",budget);
 const previous=ctl.produce(input,"fixture-old"),original=g.finish("fixture-old",{status:"COMPLETE",wire:u.canonical(previous)});
 need(original.certificate==="VALID_WITHIN_SCOPE","old fixture");
 g.start("fixture-relabelled","REFERENCE_ONLY",budget);
 const forged=JSON.parse(JSON.stringify(previous));forged.attempt_id="fixture-relabelled";
 const relabel=g.finish("fixture-relabelled",{status:"COMPLETE",wire:u.canonical(forged)});
 need(relabel.certificate==="VALID_WITHIN_SCOPE"&&relabel.truth==="FALSE"&&!relabel.verified_native,"relabel discriminator");
 g.start("fixture-malformed-unicode","REFERENCE_ONLY",budget);
 let err=null;try{g.finish("fixture-malformed-unicode",{status:"COMPLETE",wire:'"'+String.fromCharCode(0xd800)+'"'})}catch(e){err=e.message}
 const after=g.records().find(x=>x.attempt_id==="fixture-malformed-unicode");
 need(err==="invalid surrogate"&&after.state==="RUNNING","unicode lifecycle discriminator");
 const recovered=g.finish("fixture-malformed-unicode",{status:"COMPLETE",wire:u.canonical(ctl.produce(input,"fixture-malformed-unicode"))});
 need(recovered.certificate==="VALID_WITHIN_SCOPE","same attempt recovered");
 return {replay:{outcomes:replay.outcomes.length,negative:replay.negative.length,verified:replay.outcomes.filter(x=>x.certificate==="VALID_WITHIN_SCOPE").length,digest:u.digest("G056.prior-ledger-replay.v1",replay)},findings:[
 {id:"G05.6-L01",kind:"DEMONSTRATED_FIXTURE_BOUNDARY_LIMIT",observation:"Relabelled previous mathematically valid certificate accepted for new attempt when transport COMPLETE is trusted. No new temporal producer call for relabelled payload.",old_attempt:original.attempt_id,new_attempt:relabel.attempt_id,certificate:relabel.certificate,truth:relabel.truth,verified_native:relabel.verified_native,meaning:"Exact mathematical result remains correct; fresh execution provenance is not established by caller-controlled attempt labels."},
 {id:"G05.6-L02",kind:"DEMONSTRATED_RESEARCH_LEDGER_DEFECT",observation:"Unpaired UTF-16 surrogate in supplied wire throws during byte counting before terminal state is recorded.",error:err,state_after_error:after.state,subsequent_same_attempt_certificate:recovered.certificate,meaning:"Failure-to-terminal transition not total for malformed string input; use bounded byte transport and catch/classify pre-verification failures. No production path or native bypass demonstrated."}],authority:{production:false,authorizes_new_execution:false,mdp_hold:"UNCHANGED",stage1_writes:false,oi10_authority:"HOLD"}};
}
const pins={
  "g052-request-evidence-fixtures.js": "7d06935476cc795e3599d42c4618fb63aa9c73bf",
  "g051-integration-specification.json": "abfd75b768b05b520b01ba5085a8eb42e1fe1ee0",
  "g047-consolidated-contract-receipt.json": "a0522ebf60c244b20c516c4498a62516c505b8cd",
  "g035-consolidated-capability-boundary.json": "f42a63c39a23ef10712a4652cf2395bce9770c7e",
  "modern-reachable-states.tsv": "f4d9b4a7326cc3d37a65a855233656d8bd11fa90",
  "modern-reachable-actions.tsv": "91f74937e9d296bde24142bdc0868f638d967ad7",
  "modern-reachable-properties.tsv": "930ff557f5e2dbb4035be7659214ddf70f14e634",
  "modern-reachable-completion.tsv": "7d362ef862ce3152d97277021307be348a9f6919",
  "historical-strict-dangling-reference-relation.json": "502296b81330c12f25c8f73930865018dbff3468",
  "g044-reference-closure-and-property.js": "966a06735308015abfbc2f6d3ed5961e4be9bb18",
  "g043-reconstructed-rewrite-witness.js": "da084aff3a5718b823dcb2c991997ef25c7171c0",
  "g053-reference-producer.js": "9da032369c43c6bb8e050f5572c3a9d5e03303d7",
  "g053-independent-closure-checker.js": "bd06e6794346bbde0c5e47b468afb65cb25e27aa",
  "g054-scoped-ctl-certificate.js": "4bd84e1ef4e75ffbb4313d472dde93d55211bf06",
  "g054-ctl-vertical-slice-receipt.json": "940d7538f26a106b8ab821fc4a96c6807c11dd7a",
  "g055-process-probe.js": "119043b64cf9ebb748da418b25c59cf3a73087a2",
  "g055-process-probe-receipt.json": "adeab0e55a1d28e6bbe2b78d8e2f8e72e1769c3a",
  "g055-attempt-ledger.js": "cb0c47614d1dd4e7a74fd880ba2bfefbf55a99aa"
};
if(require.main===module){const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),raw={};for(const [n,p] of Object.entries(pins)){const b=fs.readFileSync(path.join(__dirname,n));need(crypto.createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex')===p,'byte pin '+n);raw[n]=Array.from(b);}
const schema=instantiate(Buffer.from(raw["g052-request-evidence-fixtures.js"]).toString('utf8'),'module.exports.tools={gitBlob,sha256,fromUtf8,utf8,canonical,digest,parseStrict,detach};');
console.log(JSON.stringify(exercise(schema,require('./g044-reference-closure-and-property.js'),require('./g043-reconstructed-rewrite-witness.js'),require('./g053-reference-producer.js').producer,require('./g053-independent-closure-checker.js').verify,require('./g054-scoped-ctl-certificate.js'),require('./g055-attempt-ledger.js'),raw,schema.tools),null,2));}
module.exports={exercise};
