'use strict';
// G05.2 strict research fixture envelope; not an execution adapter.
const dir="docs/research/semantic-engine/supplemental-research/R6-SG/SG-R09/groove/",pins={
  "g051-integration-specification.json": "abfd75b768b05b520b01ba5085a8eb42e1fe1ee0",
  "g047-consolidated-contract-receipt.json": "a0522ebf60c244b20c516c4498a62516c505b8cd",
  "g035-consolidated-capability-boundary.json": "f42a63c39a23ef10712a4652cf2395bce9770c7e",
  "modern-reachable-states.tsv": "f4d9b4a7326cc3d37a65a855233656d8bd11fa90",
  "modern-reachable-actions.tsv": "91f74937e9d296bde24142bdc0868f638d967ad7",
  "modern-reachable-properties.tsv": "930ff557f5e2dbb4035be7659214ddf70f14e634",
  "modern-reachable-completion.tsv": "7d362ef862ce3152d97277021307be348a9f6919",
  "historical-strict-dangling-reference-relation.json": "502296b81330c12f25c8f73930865018dbff3468"
};
function need(ok,msg){if(!ok)throw Error(msg)}
function decode64(s){const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/",x=s.replace(/[\r\n]/g,"");need(/^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(x),"base64");const a=[];for(let i=0;i<x.length;i+=4){const n=(alphabet.indexOf(x[i])<<18)|(alphabet.indexOf(x[i+1])<<12)|((alphabet.indexOf(x[i+2])&63)<<6)|(alphabet.indexOf(x[i+3])&63);a.push(n>>>16&255);if(x[i+2]!=="=")a.push(n>>>8&255);if(x[i+3]!=="=")a.push(n&255);}return a}
function utf8(s){const a=[];for(const c of s){const n=c.codePointAt(0);need(n<0xd800||n>0xdfff,"invalid surrogate");if(n<128)a.push(n);else if(n<2048)a.push(192|(n>>6),128|(n&63));else if(n<65536)a.push(224|(n>>12),128|((n>>6)&63),128|(n&63));else a.push(240|(n>>18),128|((n>>12)&63),128|((n>>6)&63),128|(n&63));}return a}
function fromUtf8(a){let s="";for(let i=0;i<a.length;){const b=a[i++];let n=b,k=0,min=0;if(b>=128){if(b>=194&&b<=223){n=b&31;k=1;min=128;}else if(b>=224&&b<=239){n=b&15;k=2;min=2048;}else if(b>=240&&b<=244){n=b&7;k=3;min=65536;}else throw Error("invalid UTF8");for(let j=0;j<k;j++){need(i<a.length&&(a[i]&192)===128,"invalid UTF8");n=(n<<6)|(a[i++]&63);}need(n>=min&&n<=0x10ffff&&(n<0xd800||n>0xdfff),"invalid UTF8");}s+=String.fromCodePoint(n);}return s}
function padded(bytes){const b=bytes.slice(),n=bytes.length*8;need(n<2**32,"hash length");b.push(128);while(b.length%64!==56)b.push(0);b.push(0,0,0,0,n>>>24&255,n>>>16&255,n>>>8&255,n&255);return b}
function hexWords(w){return w.map(x=>(x>>>0).toString(16).padStart(8,"0")).join("")}
function sha1(bytes){const b=padded(bytes),h=[0x67452301,0xefcdab89,0x98badcfe,0x10325476,0xc3d2e1f0],rot=(x,n)=>(x<<n)|(x>>>(32-n));for(let i=0;i<b.length;i+=64){const w=[];for(let j=0;j<16;j++){let p=i+4*j;w[j]=(b[p]<<24)|(b[p+1]<<16)|(b[p+2]<<8)|b[p+3]}for(let j=16;j<80;j++)w[j]=rot(w[j-3]^w[j-8]^w[j-14]^w[j-16],1);let [a,c,d,e,f]=h;for(let j=0;j<80;j++){let q=j<20?(c&d)|(~c&e):j<40?c^d^e:j<60?(c&d)|(c&e)|(d&e):c^d^e;let k=j<20?0x5a827999:j<40?0x6ed9eba1:j<60?0x8f1bbcdc:0xca62c1d6;const t=(rot(a,5)+q+f+k+w[j])|0;f=e;e=d;d=rot(c,30);c=a;a=t;}[a,c,d,e,f].forEach((v,j)=>h[j]=(h[j]+v)|0)}return hexWords(h)}
function sha256(bytes){const b=padded(bytes),h=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19],K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2],r=(x,n)=>(x>>>n)|(x<<(32-n));for(let i=0;i<b.length;i+=64){const w=[];for(let j=0;j<16;j++){let p=i+4*j;w[j]=(b[p]<<24)|(b[p+1]<<16)|(b[p+2]<<8)|b[p+3]}for(let j=16;j<64;j++){let x=w[j-15],y=w[j-2];w[j]=(w[j-16]+(r(x,7)^r(x,18)^(x>>>3))+w[j-7]+(r(y,17)^r(y,19)^(y>>>10)))|0;}let [a,c,d,e,f,g,j,k]=h;for(let t=0;t<64;t++){const u=(k+(r(f,6)^r(f,11)^r(f,25))+((f&g)^(~f&j))+K[t]+w[t])|0,v=((r(a,2)^r(a,13)^r(a,22))+((a&c)^(a&d)^(c&d)))|0;k=j;j=g;g=f;f=(e+u)|0;e=d;d=c;c=a;a=(u+v)|0;}[a,c,d,e,f,g,j,k].forEach((v,j)=>h[j]=(h[j]+v)|0)}return hexWords(h)}
function gitBlob(b){return sha1(utf8("blob "+b.length+"\0").concat(b))}
const limits={"wire_bytes":2000000,"depth":24,"items":150000,"string_chars":4096,"states":2000,"occurrences":6000};
function parseStrict(s){need(typeof s==="string"&&s.length<=limits.wire_bytes&&utf8(s).length<=limits.wire_bytes,"wire size");let i=0,count=0;
 function ws(){while(i<s.length&&/[ \t\r\n]/.test(s[i]))i++}
 function str(){need(s[i]==='"',"JSON string");const start=i++;while(i<s.length){const c=s[i++];if(c==="\\"){need(i<s.length,"JSON escape");i++;continue;}if(c==='"'){const v=JSON.parse(s.slice(start,i));need(v.length<=limits.string_chars&&/^[\x20-\x7e]*$/.test(v),"string domain");return v;}}throw Error("JSON string")}
 function val(depth){need(depth<=limits.depth&&++count<=limits.items,"wire structure limit");ws();const c=s[i];if(c==='"')return str();if(c==="{"){i++;ws();const o=Object.create(null);if(s[i]==="}"){i++;return o;}while(true){ws();const k=str();need(!Object.hasOwn(o,k),"duplicate key");need(!["__proto__","constructor","prototype"].includes(k),"forbidden key");ws();need(s[i++]===":","JSON colon");o[k]=val(depth+1);ws();const x=s[i++];if(x==="}")return o;need(x===",","JSON object delimiter");}}
 if(c==="["){i++;ws();const a=[];if(s[i]==="]"){i++;return a;}while(true){a.push(val(depth+1));ws();const x=s[i++];if(x==="]")return a;need(x===",","JSON array delimiter");}}
 for(const [t,v] of [["true",true],["false",false],["null",null]])if(s.startsWith(t,i)){i+=t.length;return v;}
 const m=/^-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?/.exec(s.slice(i));need(m,"JSON value");i+=m[0].length;need(/^(?:0|-?[1-9][0-9]*)$/.test(m[0])&&Number.isSafeInteger(Number(m[0])),"integer domain");return Number(m[0]);}
 const o=val(0);ws();need(i===s.length,"JSON trailing data");return o;
}
function canonical(v){if(v===null||typeof v==="boolean")return JSON.stringify(v);if(typeof v==="number"){need(Number.isSafeInteger(v)&&!Object.is(v,-0),"integer domain");return JSON.stringify(v)}if(typeof v==="string"){need(v.length<=limits.string_chars&&/^[\x20-\x7e]*$/.test(v),"string domain");return JSON.stringify(v)}if(Array.isArray(v))return "["+v.map(canonical).join(",")+"]";need(v&&[null,Object.prototype].includes(Object.getPrototypeOf(v)),"plain object");return "{"+Object.keys(v).sort().map(k=>canonical(k)+":"+canonical(v[k])).join(",")+"}"}
function digest(domain,v){return sha256(utf8(domain+"\0"+canonical(v)))}
function freeze(v){if(v&&typeof v==="object"){for(const x of Object.values(v))freeze(x);Object.freeze(v)}return v}
function detach(v){return freeze(parseStrict(canonical(v)))}
const eq=(a,b)=>canonical(a)===canonical(b),copy=x=>JSON.parse(JSON.stringify(x));
function fields(o,keys){need(o&&typeof o==="object"&&!Array.isArray(o)&&eq(Object.keys(o).sort(),keys.slice().sort()),"field shape")}
const authority={"production":false,"authorizes_new_execution":false,"mdp_hold":"UNCHANGED","stage1_writes":false,"oi10_authority":"HOLD"},modernFiles=["modern-reachable-states.tsv","modern-reachable-actions.tsv","modern-reachable-properties.tsv","modern-reachable-completion.tsv"],historicalFiles=["historical-strict-dangling-reference-relation.json"],manifestFile="g035-consolidated-capability-boundary.json",specFile="g051-integration-specification.json";
function load(raw){
 const records={},texts={};for(const [n,p] of Object.entries(pins)){need(Array.isArray(raw[n])&&gitBlob(raw[n])===p,"source byte pin");records[n]={path:dir+n,git_blob_sha1:p,sha256:sha256(raw[n]),byte_length:raw[n].length};texts[n]=fromUtf8(raw[n]);}
 const spec=JSON.parse(texts[specFile]),manifest=JSON.parse(texts[manifestFile]),prior=JSON.parse(texts["g047-consolidated-contract-receipt.json"]);
 need(eq(spec.authority,authority)&&spec.status==="SPECIFICATION_RECORDED_NOT_IMPLEMENTED"&&prior.production_readiness==="NOT_READY"&&manifest.authorizes_new_execution===false&&manifest.production===false,"research boundary");
 return {records,texts,spec,manifest};
}
function modelRef(ctx,v){need(v==="historical"||v==="modern","model version");return {research_checkpoint:ctx.spec.main_checkpoint,version:v,effective_scope:ctx.manifest.scopes[v],effective_scope_manifest:ctx.records[manifestFile],inputs:(v==="modern"?modernFiles:historicalFiles).map(n=>ctx.records[n])}}
function operation(v,kind){const initial=v==="modern"?"1234|0|0000":"0,0,0,0,0";if(kind==="verify_finite_reachable_relation")return {kind,initial_state:initial,relation_profile:"A_RAW",required_certificate:"REACHABILITY_AND_EXACT_SUCCESSOR_COVERAGE",fairness:"NONE"};need(v==="modern"&&kind==="evaluate_frozen_ctl_cell","operation scope");return {kind,initial_state:initial,relation_profile:"T",formula_id:"CTL-03",formula:"AF hasLeader",ast:["AF","hasLeader"],fairness:"NONE",required_certificate:"EXACT_SATISFACTION_SET_AND_VERIFIED_CLOSURE"}}
function makeRequest(ctx,v,kind){return detach({schema:"finite_relation_request/v1-research",model:modelRef(ctx,v),operation:operation(v,kind),route_policy:"REFERENCE_ONLY",limits,dispatchable:false,authority})}
function admit(ctx,wire){
 const r=parseStrict(wire);fields(r,["schema","model","operation","route_policy","limits","dispatchable","authority"]);
 need(r.schema==="finite_relation_request/v1-research","schema version");need(r.dispatchable===false&&eq(r.authority,authority)&&r.route_policy==="REFERENCE_ONLY","request authority");
 need(eq(r.limits,limits),"resource policy");fields(r.model,["research_checkpoint","version","effective_scope","effective_scope_manifest","inputs"]);
 need(eq(r.model,modelRef(ctx,r.model.version)),"model binding");need(eq(r.operation,operation(r.model.version,r.operation.kind)),"operation binding");
 const request=detach(r);return freeze({request,request_digest:digest("G05.request.v1",request)});
}
function occurrence(version,role,source,label,binding,target){const content={version,role,source,label,binding,target};return {id:digest("G05.occurrence.v1",content),...content}}
function buildSnapshot(ctx,v){
 const rows=n=>ctx.texts[n].trimEnd().split("\n").map(x=>x.split("\t"));let states,occurrences;
 if(v==="modern"){
 states=rows(modernFiles[0]).map(x=>({key:x[0],truth:{hasLeader:+x[1]>0,hasMsg:+x[2]>0,twoLeaders:+x[3]>0},candidate_counts:{hasLeader:+x[1],hasMsg:+x[2],twoLeaders:+x[3]}}));
 occurrences=rows(modernFiles[1]).map(([s,r,b,t])=>occurrence(v,"TRANSFORM",s,r,b,t)).concat(rows(modernFiles[2]).map(([s,r,t])=>occurrence(v,"PROPERTY",s,r,null,t)),rows(modernFiles[3]).map(([s,r,t])=>occurrence(v,"COMPLETION",s,r,null,t)));
 }else{const h=JSON.parse(ctx.texts[historicalFiles[0]]);states=h.states.map(x=>({key:x.key,truth:x.properties,candidate_counts:null}));occurrences=h.arcs.map(x=>occurrence(v,"TRANSFORM",x.source,x.rule,String(x.message),x.target));for(const s of h.states){for(const [p,t] of Object.entries(s.properties))if(t)occurrences.push(occurrence(v,"PROPERTY",s.key,p,null,s.key));if(s.transformer_outdegree===0)occurrences.push(occurrence(v,"COMPLETION",s.key,"deadlock-completion",null,s.key));}}
 return detach({schema:"finite_relation_snapshot/v1-research",version:v,model_digest:digest("G05.model.v1",modelRef(ctx,v)),initial:operation(v,"verify_finite_reachable_relation").initial_state,states,occurrences,origin:"FROZEN_REFERENCE_PROJECTION"});
}
function validateSnapshot(s,v){
 fields(s,["schema","version","model_digest","initial","states","occurrences","origin"]);need(s.schema==="finite_relation_snapshot/v1-research"&&s.version===v&&s.origin==="FROZEN_REFERENCE_PROJECTION","snapshot schema");
 need(Array.isArray(s.states)&&Array.isArray(s.occurrences)&&s.states.length<=limits.states&&s.occurrences.length<=limits.occurrences,"snapshot resource limit");
 const S=new Set(),ids=new Set(),keys=["hasLeader","hasMsg","twoLeaders"];
 for(const x of s.states){fields(x,["key","truth","candidate_counts"]);need(typeof x.key==="string"&&!S.has(x.key),"state identity");S.add(x.key);fields(x.truth,keys);need(keys.every(k=>typeof x.truth[k]==="boolean"),"truth type");if(v==="historical")need(x.candidate_counts===null,"historical candidate scope");else{fields(x.candidate_counts,keys);need(keys.every(k=>Number.isSafeInteger(x.candidate_counts[k])&&x.candidate_counts[k]>=0&&x.truth[k]===(x.candidate_counts[k]>0)),"candidate type");}}
 need(S.has(s.initial),"initial endpoint");
 for(const e of s.occurrences){fields(e,["id","version","role","source","label","binding","target"]);need(e.version===v&&S.has(e.source)&&S.has(e.target),"occurrence endpoint");need(["TRANSFORM","PROPERTY","COMPLETION"].includes(e.role)&&typeof e.label==="string","occurrence role");if(e.role==="TRANSFORM")need(typeof e.binding==="string"&&/^[1-4](?:,[1-4]){0,2}$/.test(e.binding)&&["create-msg","del-proc","forward","discard","leader"].includes(e.label),"transform binding");else need(e.binding===null&&e.source===e.target&&(e.role==="PROPERTY"?keys.includes(e.label):e.label==="deadlock-completion"),"derived role");need(e.id===occurrence(v,e.role,e.source,e.label,e.binding,e.target).id&&!ids.has(e.id),"occurrence identity");ids.add(e.id);}
 return true;
}
function sealEvidence(admitted,snapshot){return detach({schema:"finite_relation_evidence/v1-research",request_digest:admitted.request_digest,snapshot_digest:digest("G05.snapshot.v1",snapshot),attempt_id:null,execution:"NOT_RUN",truth:"NOT_APPLICABLE",certificate:"NOT_CHECKED",native_provenance:"NOT_APPLICABLE",authority,snapshot})}
function inspectEvidence(ctx,admitted,wire){
 const e=parseStrict(wire);fields(e,["schema","request_digest","snapshot_digest","attempt_id","execution","truth","certificate","native_provenance","authority","snapshot"]);
 need(e.schema==="finite_relation_evidence/v1-research","evidence schema");need(e.request_digest===admitted.request_digest,"evidence request binding");need(e.attempt_id===null&&e.execution==="NOT_RUN"&&e.truth==="NOT_APPLICABLE"&&e.certificate==="NOT_CHECKED"&&e.native_provenance==="NOT_APPLICABLE"&&eq(e.authority,authority),"evidence authority");
 validateSnapshot(e.snapshot,admitted.request.model.version);
 need(e.snapshot_digest===digest("G05.snapshot.v1",e.snapshot),"snapshot digest");
 need(eq(e.snapshot,buildSnapshot(ctx,admitted.request.model.version)),"snapshot source correspondence");
 return detach(e);
}
function exercise(raw){
 const vectors=[["", "da39a3ee5e6b4b0d3255bfef95601890afd80709","e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"],["abc","a9993e364706816aba3e25717850c26c9cd0d89d","ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"],["abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq","84983e441c3bd26ebaae4aa1f95129e5e54670f1","248d6a61d20638b8e5c026930c3e6039a33ce45964ff2167f6ecedd419db06c1"]];
 for(const [s,h1,h2] of vectors)need(sha1(utf8(s))===h1&&sha256(utf8(s))===h2,"hash known vector");
 const ctx=load(raw),fixtures=[],requests=[];
 for(const [v,k] of [["historical","verify_finite_reachable_relation"],["modern","verify_finite_reachable_relation"],["modern","evaluate_frozen_ctl_cell"]]){
 const request=makeRequest(ctx,v,k),a=admit(ctx,canonical(request)),s=buildSnapshot(ctx,v),e=sealEvidence(a,s),verified=inspectEvidence(ctx,a,canonical(e));need(eq(e,verified),"fixture roundtrip");
 const roles={};for(const x of s.occurrences)roles[x.role]=(roles[x.role]||0)+1;
 const support=new Set(s.occurrences.filter(x=>x.role==="TRANSFORM").map(x=>canonical([x.source,x.label,x.target])));
 fixtures.push({version:v,operation:k,request_digest:a.request_digest,snapshot_digest:e.snapshot_digest,states:s.states.length,roles,transform_support:support.size,roundtrip:true});requests.push({request,request_digest:a.request_digest});}
 need(new Set(fixtures.map(x=>x.request_digest)).size===3&&fixtures[1].snapshot_digest===fixtures[2].snapshot_digest,"identity lanes");
 const a=admit(ctx,canonical(requests[2].request)),s=buildSnapshot(ctx,"modern"),e=sealEvidence(a,s),neg=[],pos=[];
 function reject(name,expected,fn){let actual="NOT_REJECTED";try{fn()}catch(err){actual=err.message}need(actual===expected,name+" "+actual);neg.push({name,expected,actual,rejected:true})}
 function req(name,expected,mut){reject(name,expected,()=>{const q=copy(a.request);mut(q);admit(ctx,canonical(q))})}
 function ev(name,expected,mut,rehash=false){reject(name,expected,()=>{const q=copy(e);mut(q);if(rehash)q.snapshot_digest=digest("G05.snapshot.v1",q.snapshot);inspectEvidence(ctx,a,canonical(q))})}
 reject("source byte change","source byte pin",()=>{const z={...raw,[modernFiles[0]]:raw[modernFiles[0]].concat(10)};load(z)});
 for(const [name,wire,err] of [["duplicate key",'{"x":1,"x":2}',"duplicate key"],["escaped duplicate",'{"x":1,"\\u0078":2}',"duplicate key"],["nested duplicate",'{"a":{"x":1,"x":2}}',"duplicate key"],["prototype key",'{"__proto__":{}}',"forbidden key"],["constructor key",'{"constructor":1}',"forbidden key"],["float",'{"x":1.0}',"integer domain"],["exponent",'{"x":1e0}',"integer domain"],["negative zero",'{"x":-0}',"integer domain"],["unsafe integer",'{"x":9007199254740992}',"integer domain"],["nonASCII wire string",'{"x":"\\u00e9"}',"string domain"],["trailing bytes",'{}{}',"JSON trailing data"],["deep nesting","[".repeat(26)+"0"+"]".repeat(26),"wire structure limit"],["oversize wire"," ".repeat(limits.wire_bytes+1),"wire size"]])reject(name,err,()=>parseStrict(wire));
 req("unknown request field","field shape",q=>q.expected_verdict=false);
 req("unsupported schema","schema version",q=>q.schema="v2");
 req("dispatch escalation","request authority",q=>q.dispatchable=true);
 req("native route","request authority",q=>q.route_policy="NATIVE_ONLY");
 req("changed resource policy","resource policy",q=>q.limits.states++);
 req("model byte digest substituted","model binding",q=>q.model.inputs[0].sha256="0".repeat(64));
 req("model scope substituted","model binding",q=>q.model.effective_scope.binary_sha256="changed");
 req("formula changed","operation binding",q=>q.operation.formula="EF hasLeader");
 req("AST changed","operation binding",q=>q.operation.ast=["EF","hasLeader"]);
 req("relation changed","operation binding",q=>q.operation.relation_profile="N_TOTAL");
 ev("request digest replay","evidence request binding",q=>q.request_digest=fixtures[1].request_digest);
 ev("native provenance promotion","evidence authority",q=>q.native_provenance="VERIFIED_WITHIN_SCOPE");
 ev("claimed completed execution","evidence authority",q=>q.execution="COMPLETE");
 ev("duplicate state","state identity",q=>q.snapshot.states[1]=q.snapshot.states[0],true);
 ev("truth boolean as integer","truth type",q=>q.snapshot.states[0].truth.hasLeader=0,true);
 ev("dangling target","occurrence endpoint",q=>q.snapshot.occurrences[0].target="missing",true);
 ev("duplicate occurrence ID","occurrence identity",q=>q.snapshot.occurrences[1]=q.snapshot.occurrences[0],true);
 ev("role substitution","derived role",q=>q.snapshot.occurrences[0].role="PROPERTY",true);
 ev("same support occurrence collapse","snapshot source correspondence",q=>{const x=q.snapshot.occurrences,idx=x.findIndex(z=>z.role==="TRANSFORM"&&z.source==="3|0|3300"&&z.binding==="3,1,3");need(idx>=0,"control fixture");x.splice(idx,1)},true);
 ev("changed valid occurrence with recomputed digest","snapshot source correspondence",q=>{const x=q.snapshot.occurrences[0];q.snapshot.occurrences[0]=occurrence("modern","TRANSFORM",x.source,x.label,"1",x.source)},true);
 ev("snapshot bytes changed without digest","snapshot digest",q=>q.snapshot.states.reverse());
 ev("state budget exceeded","snapshot resource limit",q=>{while(q.snapshot.states.length<=limits.states)q.snapshot.states.push(q.snapshot.states[0])},false);
 const reordered=Object.fromEntries(Object.entries(a.request).reverse());need(admit(ctx,JSON.stringify(reordered)).request_digest===a.request_digest,"canonical key order");pos.push("object-key order invariance");
 const mutable=copy(a.request),sealed=admit(ctx,JSON.stringify(mutable));mutable.operation.ast[0]="EF";need(sealed.request.operation.ast[0]==="AF"&&Object.isFrozen(sealed.request.operation.ast),"request detachment");pos.push("detached request nested freeze");
 const ms=copy(s),de=sealEvidence(a,ms);ms.states[0].truth.hasLeader=true;need(!de.snapshot.states[0].truth.hasLeader&&Object.isFrozen(de.snapshot.states[0].truth),"evidence detachment");pos.push("detached evidence nested freeze");
 const same=s.occurrences.filter(x=>x.role==="TRANSFORM"&&x.source==="3|0|3300"&&x.target===x.source&&x.label==="forward");need(same.length===2&&same[0].id!==same[1].id,"multiplicity");pos.push("two bindings at equal support preserve distinct IDs");
 const roleIds=["TRANSFORM","PROPERTY","COMPLETION"].map(role=>occurrence("modern",role,"x","x",null,"x").id);need(new Set(roleIds).size===3,"role namespace");pos.push("role-separated identity synthetic hash discriminator");
 need(sha256(utf8("abc"))!==digest("G05.request.v1","abc")&&digest("G05.request.v1","abc")!==digest("G05.snapshot.v1","abc"),"domain separation");pos.push("domain separation");
 return {source_records:ctx.records,fixtures,requests,negative:neg,positive:pos,hash_vectors:vectors.length,authority};
}
if(require.main===module){const fs=require('node:fs'),path=require('node:path'),raw={};for(const n of Object.keys(pins))raw[n]=Array.from(fs.readFileSync(path.join(__dirname,n)));console.log(JSON.stringify(exercise(raw),null,2));}
module.exports={load,makeRequest,admit,buildSnapshot,sealEvidence,inspectEvidence,exercise};
