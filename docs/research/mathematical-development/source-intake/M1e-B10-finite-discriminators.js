// Bounded discriminators, not independent proof qualification.
function run(){
 const stats={}; const ck=(k,p)=>{stats[k]=(stats[k]||0)+1;if(!p)throw Error(k+" "+stats[k]);};
 const sub=(a,b)=>(a&b)===a, range=n=>Array.from({length:n},(_,i)=>i);
 // Finite-depth analogue: all properties of 8 binary words, all prefixes; nonempty fixed completion families.
 const words=range(8).map(x=>x.toString(2).padStart(3,"0")), prefixes=["","0","1","00","01","10","11",...words];
 for(let mask=0;mask<256;mask++){const p=words.filter((_,i)=>mask>>i&1);const verdict=u=>{const e=words.filter(w=>w.startsWith(u));return e.every(w=>p.includes(w))?"T":e.every(w=>!p.includes(w))?"F":"U";};
 for(const u of prefixes){const v=verdict(u);if(v!=="U")for(const t of prefixes.filter(t=>t.startsWith(u)))ck("prefix",verdict(t)===v);ck("prefix",v==="T"||v==="F"||v==="U");}
 }
 // Exhaustive finite raw graphs: independently compute transitive closure and BFS; closure cover, exact census, unsafe exclusion.
 for(let g=0;g<512;g++){const xs=range(3),edge=(a,b)=>!!(g&(1<<(3*a+b)));const tc=xs.map(a=>xs.map(b=>a===b||edge(a,b)));for(let k of xs)for(let a of xs)for(let b of xs)tc[a][b]=tc[a][b]||tc[a][k]&&tc[k][b];const post=s=>xs.reduce((m,b)=>xs.some(a=>(s>>a&1)&&edge(a,b))?m|1<<b:m,0);
 for(let i=0;i<8;i++){let b=i;while((b|post(b))!==b)b|=post(b);const ref=xs.reduce((m,z)=>xs.some(a=>(i>>a&1)&&tc[a][z])?m|1<<z:m,0);ck("cover",b===ref);for(let k=0;k<8;k++)if(sub(i,k)&&sub(post(k),k)){ck("cover",sub(ref,k));for(let bad=0;bad<8;bad++)if(!(bad&k))ck("cover",!(ref&bad));}}
 // quotient induced by fixed partition {0,1},{2}; verify local class-successor equality iff every length-one abstract walk lifts.
 const q=[0,0,1];const c=a=>xs.reduce((m,b)=>edge(a,b)?m|1<<q[b]:m,0);const Q=[c(0)|c(1),c(2)];
 const ok=c(0)===Q[0]&&c(1)===Q[0]&&c(2)===Q[1];const walks=(a,steps)=>{if(!steps.length)return true;return xs.some(b=>edge(a,b)&&q[b]===steps[0]&&walks(b,steps.slice(1)));};
 const abs=(start,seq)=>{let a=start;for(const b of seq){if(!(Q[a]>>b&1))return false;a=b;}return true;};let all=true;for(let a of xs)for(let seq of [[0],[1],[0,0],[0,1],[1,0],[1,1]])if(abs(q[a],seq)&&!walks(a,seq))all=false;ck("quotient",ok===all);
 if(ok)for(let a of xs)ck("quotient",c(a)===0?(Q[q[a]]===0):Q[q[a]]!==0);
 }
 // Complete/partial successor outcomes. Known witnessed subset; compare sound definite bits against complete alternatives.
 const evals=(s,p)=>[!!(s&p),sub(s,p),s!==0&&sub(s,p)];
 for(let actual=0;actual<8;actual++)for(let p=0;p<8;p++)for(let observed=0;observed<8;observed++)if(sub(observed,actual)){
 const v=evals(actual,p);if(observed&p)ck("successor",v[0]);if(observed&~p){ck("successor",!v[1]);ck("successor",!v[2]);}if(observed===actual)ck("successor",evals(observed,p).every((x,j)=>x===v[j]));
 }
 // Finite cancellation/publication abstract transition graph; exact state and edge census.
 function explore(fence){const seen=new Set([0]),queue=[0];let edges=0;for(let s of queue){const checked=s&1,cancel=s&2,pub=s&4;const next=[];if(s===0)next.push(1);if(!cancel&&!pub)next.push(s|2);if(checked&&!pub&&(!fence||!cancel))next.push(s|4);for(let t of next){edges++;if(!seen.has(t)){seen.add(t);queue.push(t);}}}return {seen,edges};}
 const a=explore(false),b=explore(true);ck("fence",a.seen.size===6&&a.edges===5&&a.seen.has(7));ck("fence",b.seen.size===5&&b.edges===4&&!b.seen.has(7));
 // Deadline profile: integer clock, closed interval [trigger,expiry], complete event inventory only.
 for(let t=0;t<4;t++)for(let d=0;d<4;d++)for(let end=t;end<8;end++)for(let events=0;events<256;events++){
 const due=t+d,known=range(end+1).filter(x=>events>>x&1),within=known.some(x=>x>=t&&x<=due);
 if(end>=due&&!within)ck("deadline",!range(8).some(x=>(events>>x&1)&&x>=t&&x<=due));
 if(within)ck("deadline",range(8).some(x=>(events>>x&1)&&x>=t&&x<=due));
 }
 return stats;
}
console.log(JSON.stringify(run(),null,2));
