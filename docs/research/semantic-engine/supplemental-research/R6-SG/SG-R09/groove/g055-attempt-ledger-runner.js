'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
function need(x,m){if(!x)throw Error(m)}
function instantiate(src,extra=""){const module={exports:{}};new Function("module","require",src+"\n"+extra)(module,{main:null});return module.exports}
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
  "g055-process-probe-receipt.json": "adeab0e55a1d28e6bbe2b78d8e2f8e72e1769c3a"
},raw={};
for(const [n,p] of Object.entries(pins)){const b=fs.readFileSync(path.join(__dirname,n));need(crypto.createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex')===p,'byte pin '+n);raw[n]=Array.from(b);}
const schema=instantiate(Buffer.from(raw["g052-request-evidence-fixtures.js"]).toString('utf8'),'module.exports.tools={gitBlob,sha256,fromUtf8,utf8,canonical,digest,parseStrict,detach};');
if(require.main===module)console.log(JSON.stringify(require('./g055-attempt-ledger.js').exercise(schema,require('./g044-reference-closure-and-property.js'),require('./g043-reconstructed-rewrite-witness.js'),require('./g053-reference-producer.js').producer,require('./g053-independent-closure-checker.js').verify,require('./g054-scoped-ctl-certificate.js'),raw,schema.tools),null,2));
