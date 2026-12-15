'use strict';
// Local synthetic worker boundary; not a GROOVE runner or security sandbox.
const {spawn}=require('node:child_process');
const assert=require('node:assert/strict');
const crypto=require('node:crypto');
const limits=Object.freeze({timeout_ms:2000,output_bytes:4096});
function probe(mode){
 return new Promise((resolve,reject)=>{
  const child=spawn(process.execPath,[__filename,'worker',mode],{stdio:['ignore','pipe','pipe'],shell:false,env:{}});
  let reason=null,bytes=0,parts=[],ready=false,timer;
  function stop(r){if(reason===null){reason=r;child.kill('SIGKILL');}}
  timer=setTimeout(()=>stop('TIMEOUT'),limits.timeout_ms);
  child.on('error',e=>{clearTimeout(timer);reject(e)});
  child.stdout.on('data',b=>{bytes+=b.length;if(bytes>limits.output_bytes){stop('RESOURCE_LIMIT');return;}if(reason===null)parts.push(b);});
  child.stderr.on('data',b=>{bytes+=b.length;if(bytes>limits.output_bytes)stop('RESOURCE_LIMIT');if(b.toString().includes('READY')){ready=true;if(mode==='cancel')stop('CANCELLED');}});
  child.on('close',(code,signal)=>{clearTimeout(timer);let status=reason,body=null;
   if(status===null){if(code!==0)status='ERROR';else{try{body=JSON.parse(Buffer.concat(parts).toString('utf8'));status='COMPLETE';}catch{status='INVALID_OUTPUT';}}}
   resolve({mode,status,code,signal,ready,bytes,body:status==='COMPLETE'?body:null,reaped:true});
  });
 });
}
async function exercise(){
 const cases=[['ok','COMPLETE'],['timeout','TIMEOUT'],['cancel','CANCELLED'],['overflow','RESOURCE_LIMIT'],['crash','ERROR'],['truncated','INVALID_OUTPUT'],['ok','COMPLETE']];
 const rows=[];for(const [mode,expected] of cases){const r=await probe(mode);assert.equal(r.status,expected);assert.equal(r.reaped,true);if(expected!=='COMPLETE')assert.equal(r.body,null);if(['TIMEOUT','CANCELLED','RESOURCE_LIMIT'].includes(expected))assert.equal(r.signal,'SIGKILL');if(mode==='cancel')assert.equal(r.ready,true);rows.push(r);}
 assert.deepEqual(rows[0].body,rows.at(-1).body);assert.deepEqual(rows[0].body,{value:'fixture',child_only:1});
 assert.equal(globalThis.child_only,undefined);
 return {node:process.version,platform:process.platform,limits,rows,source_sha256:crypto.createHash('sha256').update(require('node:fs').readFileSync(__filename)).digest('hex')};
}
if(process.argv[2]==='worker'){
 const mode=process.argv[3];globalThis.child_only=1;
 if(mode==='ok')process.stdout.write(JSON.stringify({value:'fixture',child_only:globalThis.child_only}));
 else if(mode==='timeout'||mode==='cancel'){process.stderr.write('READY\n');setInterval(()=>{},1000);}
 else if(mode==='overflow'){process.stdout.write('x'.repeat(8192));setInterval(()=>{},1000);}
 else if(mode==='crash'){process.stdout.write('{"value":"untrusted"}');process.exitCode=7;}
 else if(mode==='truncated')process.stdout.write('{"value":');
 else process.exitCode=9;
}else if(require.main===module)exercise().then(x=>console.log(JSON.stringify(x,null,2))).catch(e=>{console.error(e);process.exitCode=1;});
module.exports={probe,exercise};
