'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const pins={
  "g052-request-evidence-fixtures.js": "7d06935476cc795e3599d42c4618fb63aa9c73bf",
  "g052-request-evidence-fixtures-receipt.json": "633f3ffb862e0cc86f4b45c4b4b495dcb5b97ec5",
  "g044-reference-closure-and-property.js": "966a06735308015abfbc2f6d3ed5961e4be9bb18",
  "g043-reconstructed-rewrite-witness.js": "da084aff3a5718b823dcb2c991997ef25c7171c0",
  "GROOVE-G03.3.1-modern-carrier-and-rule-derivation.md": "97ada62bacc776423c44863731975172bbde018f",
  "g051-integration-specification.json": "abfd75b768b05b520b01ba5085a8eb42e1fe1ee0",
  "g047-consolidated-contract-receipt.json": "a0522ebf60c244b20c516c4498a62516c505b8cd",
  "g035-consolidated-capability-boundary.json": "f42a63c39a23ef10712a4652cf2395bce9770c7e",
  "modern-reachable-states.tsv": "f4d9b4a7326cc3d37a65a855233656d8bd11fa90",
  "modern-reachable-actions.tsv": "91f74937e9d296bde24142bdc0868f638d967ad7",
  "modern-reachable-properties.tsv": "930ff557f5e2dbb4035be7659214ddf70f14e634",
  "modern-reachable-completion.tsv": "7d362ef862ce3152d97277021307be348a9f6919",
  "historical-strict-dangling-reference-relation.json": "502296b81330c12f25c8f73930865018dbff3468"
};
function need(x,m){if(!x)throw Error(m)}
const key=JSON.stringify,copy=x=>JSON.parse(key(x)),authority={"production":false,"authorizes_new_execution":false,"mdp_hold":"UNCHANGED","stage1_writes":false,"oi10_authority":"HOLD"};
const raw={};for(const [n,p] of Object.entries(pins)){const b=fs.readFileSync(path.join(__dirname,n));need(crypto.createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex')===p,'byte pin '+n);raw[n]=Array.from(b);}
function instantiate(src,extra=""){const module={exports:{}};new Function("module","require",src+"\n"+extra)(module,{main:null});return module.exports;}
const schema=instantiate(Buffer.from(raw["g052-request-evidence-fixtures.js"]).toString('utf8'),'module.exports.tools={gitBlob,sha256,fromUtf8,utf8,canonical,digest,parseStrict,detach};');
const coordinate=require('./g044-reference-closure-and-property.js'),graph=require('./g043-reconstructed-rewrite-witness.js'),{producer}=require('./g053-reference-producer.js'),{verify}=require('./g053-independent-closure-checker.js');
function exercise(schema,coordinate,graph,raw,canonical){
 const ctx=schema.load(raw),prior=JSON.parse(canonical.fromUtf8(raw["g052-request-evidence-fixtures-receipt.json"])),fixtures=[],runs=[],cache=new Map(),rejections=[],positives=[],ref={};
 need(prior.status==="PASS_SCOPED_DETACHED_REQUEST_EVIDENCE_FIXTURES"&&prior.production===false,"predecessor boundary");
 for(const v of ["historical","modern"]){const req=schema.admit(ctx,canonical.canonical(schema.makeRequest(ctx,v,"verify_finite_reachable_relation"))),snapshot=schema.buildSnapshot(ctx,v),fixture=schema.inspectEvidence(ctx,req,canonical.canonical(schema.sealEvidence(req,snapshot)));
 const old=prior.result.fixtures.find(x=>x.version===v&&x.operation==="verify_finite_reachable_relation");need(req.request_digest===old.request_digest&&fixture.snapshot_digest===old.snapshot_digest,"G05.2 fixture identity");ref[v]={req,fixture};fixtures.push({version:v,request_digest:req.request_digest,snapshot_digest:fixture.snapshot_digest});
 for(const bound of v==="modern"?Array.from({length:17},(_,i)=>i):[0,15,16]){const attempt="fixture-"+v+"-"+bound,e=producer(req,fixture.snapshot_digest,bound,attempt,coordinate),detached=canonical.parseStrict(canonical.canonical(e)),checked=verify(req,fixture,detached,attempt,bound,graph,cache);runs.push({version:v,bound,attempt,certificate_digest:canonical.digest("G05.closure.computation.v1",detached),...checked});}}
 const {req,fixture}=ref.modern,full=producer(req,fixture.snapshot_digest,16,"fixture-modern-16",coordinate),p15=producer(req,fixture.snapshot_digest,15,"fixture-modern-15",coordinate);
 function mutate(label,expected,base,fn){let actual="NOT_REJECTED";try{const z=copy(base);fn(z);verify(req,fixture,z,base.attempt_id,base.bound,graph,cache)}catch(e){actual=e.message}need(actual===expected,label+" "+actual);rejections.push({name:label,expected,actual,rejected:true})}
 mutate("wrong request digest","attempt/request binding",full,x=>x.request_digest="0".repeat(64));
 mutate("wrong snapshot digest","attempt/request binding",full,x=>x.snapshot_digest="0".repeat(64));
 mutate("wrong attempt","attempt/request binding",full,x=>x.attempt_id="fixture-other");
 mutate("changed depth","attempt/request binding",p15,x=>x.bound=16);
 mutate("authority promotion","result authority",full,x=>x.authority.production=true);
 mutate("duplicate state","state inventory",full,x=>x.states.push(x.states[0]));
 mutate("duplicate action","duplicate action",full,x=>x.actions.push(x.actions[0]));
 mutate("dangling target","action endpoint or source expansion",full,x=>x.actions[0][3]="unknown");
 mutate("fake expanded frontier","expansion boundary",p15,x=>x.expanded=x.states.slice());
 mutate("full discovery claimed complete","closure disposition",p15,x=>x.claimed_status="COMPLETE");
 mutate("missing non-parent self occurrence","exact successor coverage",full,x=>{const i=x.actions.findIndex(a=>a[0]==="3|0|3300"&&a[2]==="3,1,3");need(i>=0,"control");x.actions.splice(i,1)});
 mutate("same support binding corruption","exact successor coverage",full,x=>{const a=x.actions.find(a=>a[0]==="3|0|3300"&&a[2]==="3,1,3");a[2]="3,4,3"});
 mutate("wrong rank","shortest ranks",full,x=>x.ranks[1][1]++);
 mutate("parent coverage missing","parent coverage",full,x=>x.parents.pop());
 mutate("wrong local truth","local truth",full,x=>x.valuations[0].truth.hasLeader=true);
 mutate("duplicate valuation","valuation inventory",full,x=>x.valuations.push(x.valuations[0]));
 mutate("synthetic premature completion","completion evidence",p15,x=>x.completion.push(["1234|1|4444","deadlock-completion","1234|1|4444"]));
 const c15=runs.find(x=>x.version==="modern"&&x.bound===15),c16=runs.find(x=>x.version==="modern"&&x.bound===16),h16=runs.find(x=>x.version==="historical"&&x.bound===16);
 need(c15.states===1081&&c15.occurrences===3813&&c15.frontier.length===2&&c15.two_leaders_absent==="UNKNOWN"&&c16.occurrences===3816&&c16.status==="VERIFIED_CLOSED_REFERENCE"&&c16.two_leaders_absent==="TRUE"&&h16.states===240&&h16.occurrences===806,"closure discriminator");
 const missing=full.actions.filter(a=>c15.frontier.includes(a[0]));need(missing.length===3&&missing.every(a=>p15.states.includes(a[3])),"missing existing-endpoint actions");positives.push("complete carrier not complete occurrence relation");
 const incomplete=copy(full);incomplete.valuations.pop();const partialVal=verify(req,fixture,incomplete,full.attempt_id,full.bound,graph,cache);need(partialVal.status==="VERIFIED_CLOSED_REFERENCE"&&partialVal.two_leaders_absent==="UNKNOWN","missing evaluation remains unknown");positives.push("closure independent of valuation completeness");
 const early4=runs.find(x=>x.version==="modern"&&x.bound===4),early5=runs.find(x=>x.version==="modern"&&x.bound===5);need(early4.leader_exists==="UNKNOWN"&&early5.leader_exists==="TRUE"&&early5.status==="VERIFIED_PARTIAL_REFERENCE","positive witness before closure");positives.push("positive property witness before closure");
 const again=producer(req,fixture.snapshot_digest,16,"fixture-modern-16",coordinate);need(canonical.canonical(again)===canonical.canonical(full),"deterministic reference repeat");positives.push("deterministic same-attempt fixture replay (not runtime freshness)");
 const detached=canonical.parseStrict(canonical.canonical(full));full.actions[0][3]="tampered";need(detached.actions[0][3]!=="tampered","producer isolation");positives.push("serialized producer output detachment");
 return {fixtures,runs,missing_occurrences:missing,rejections,positives,distinct_oracle_states:cache.size,partial_valuation_case:partialVal,authority};
}
if(require.main===module)console.log(JSON.stringify(exercise(schema,coordinate,graph,raw,schema.tools),null,2));
