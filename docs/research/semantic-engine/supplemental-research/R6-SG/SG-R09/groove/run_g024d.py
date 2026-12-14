#!/usr/bin/env python3
"""Acquire exact qualified archives, run native LTL with Java 8, preserve evidence."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import subprocess
import tempfile
import time
import zipfile

HERE=Path(__file__).resolve().parent
BINARY_SHA='c8f879793d0936543963bb849ffc82109cfc6c796c115a42f79db4c50a50bd93'
GRAMMAR_SHA='a2a1f146c3d689001d96f02acd9fa468658520a2a6ca57e754bd331b3ec5ce71'
BINARY_URLS=['https://downloads.sourceforge.net/project/groove/groove/5.7.0/groove-5_7_0-bin.zip','https://sourceforge.net/projects/groove/files/groove/5.7.0/groove-5_7_0-bin.zip/download']
GRAMMAR_URL='https://raw.githubusercontent.com/nl-utwente-groove/nl-utwente-groove.github.io/69cd2db92679c5378eeb5e199372d1e265c1cd95/grammars/leader-election.gps.zip'

def need(ok,msg):
    if not ok:raise RuntimeError(msg)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verify(p,size,digest):need(p.is_file() and p.stat().st_size==size and sha(p)==digest,'archive pin mismatch: '+str(p))
def inventory(root):return {str(p.relative_to(root)):sha(p) for p in sorted(root.rglob('*')) if p.is_file()}
def unpack(p,d):
    d.mkdir();root=d.resolve()
    with zipfile.ZipFile(p) as z:
        names=z.namelist();need(len(names)==len(set(names)) and z.testzip() is None,'ZIP integrity');need(sum(i.file_size for i in z.infolist())<=200_000_000,'ZIP expansion limit')
        for i in z.infolist():
            n=PurePosixPath(i.filename);target=(d/i.filename).resolve();need(not n.is_absolute() and '..' not in n.parts and '\\' not in i.filename and (target==root or root in target.parents) and not stat.S_ISLNK(i.external_attr>>16),'unsafe ZIP entry')
        z.extractall(d)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--evidence',type=Path,required=True);p.add_argument('--binary',type=Path);p.add_argument('--grammar',type=Path);a=p.parse_args();ev=a.evidence.resolve();ev.mkdir(parents=True,exist_ok=True)
    rec={'status':'INCOMPLETE','stage':'START','run':{k:os.environ.get(k) for k in ['GITHUB_SHA','GITHUB_RUN_ID','GITHUB_RUN_ATTEMPT']}}
    def save():(ev/'ltl-receipt.json').write_text(json.dumps(rec,indent=2,sort_keys=True)+'\n')
    def run(name,cmd,seconds,cwd=None):
        with (ev/(name+'.log')).open('wb') as log:
            r=subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,timeout=seconds,cwd=cwd)
        need(r.returncode==0,name+' exit '+str(r.returncode));return r.returncode
    def acquire(dst,urls,size,digest,provided):
        if provided:verify(provided,size,digest);return provided.resolve()
        for i,url in enumerate(urls):
            with (ev/(dst.name+f'.download-{i}.log')).open('wb') as log:
                try:r=subprocess.run(['curl','--fail','--location','--silent','--show-error','--connect-timeout','15','--max-time','80','--output',str(dst),url],stdout=log,stderr=subprocess.STDOUT,timeout=90)
                except subprocess.TimeoutExpired:continue
            if r.returncode==0 and dst.is_file() and dst.stat().st_size==size and sha(dst)==digest:return dst
        raise RuntimeError('exact archive acquisition failed: '+dst.name)
    save()
    try:
        with tempfile.TemporaryDirectory(prefix='g024d-') as td:
            tmp=Path(td);rec['stage']='ACQUISITION';save()
            b=acquire(tmp/'binary.zip',BINARY_URLS,32988998,BINARY_SHA,a.binary);g=acquire(tmp/'grammar.zip',[GRAMMAR_URL],8139,GRAMMAR_SHA,a.grammar);rec.update(binary_sha256=sha(b),grammar_sha256=sha(g));save()
            unpack(b,tmp/'bin');unpack(g,tmp/'grammar');root=tmp/'bin'/'groove-5_7_0';gpses=list((tmp/'grammar').rglob('*.gps'));need(len(gpses)==1 and gpses[0].is_dir(),'grammar root');gps=gpses[0];before=inventory(gps);(ev/'grammar-before.json').write_text(json.dumps(before,indent=2,sort_keys=True)+'\n')
            try:
                rec['stage']='COMPILE';save();run('java-version',['java','-version'],15);run('javac-version',['javac','-version'],15)
                need('1.8.' in (ev/'java-version.log').read_text() and '1.8.' in (ev/'javac-version.log').read_text(),'Java 8 required')
                # Read the original Generator manifest, retain classpath order, do not install missing JUnit.
                with zipfile.ZipFile(root/'bin'/'Generator.jar') as z:manifest=z.read('META-INF/MANIFEST.MF').decode().replace('\r\n','\n').replace('\n ','')
                cp_line=next(l for l in manifest.splitlines() if l.startswith('Class-Path: '));paths=[(root/'bin'/v).resolve() for v in cp_line.split(': ',1)[1].split()];missing=[str(x.relative_to(root)) for x in paths if not x.is_file()];need(missing==['lib/junit-4_8_2.jar'],'unexpected historical manifest dependency gap: '+str(missing));rec['known_missing_classpath']=missing;save()
                cp=os.pathsep.join(str(x) for x in paths if x.is_file());classes=tmp/'classes';classes.mkdir();run('javac',['javac','-source','8','-target','8','-cp',cp,'-d',str(classes),str(HERE/'HistoricalCtl.java'),str(HERE/'HistoricalLtl.java'),str(HERE/'LtlAutomatonPreflight.java')],60)
                cmd=['java','-Djava.awt.headless=true','-Xmx1024m','-cp',str(classes)+os.pathsep+cp]
                rec['stage']='TRANSLATION_PREFLIGHT';save();run('automaton-preflight',cmd+['LtlAutomatonPreflight'],30,cwd=root/'bin')
                rec['stage']='LIVE_NATIVE_LTL';rec['formulas']=[];save();deadline=time.monotonic()+180
                for i in range(1,7):
                    # Aggregate 180-second native search budget, not 180 seconds per formula.
                    left=deadline-time.monotonic();need(left>0,'aggregate native budget exhausted')
                    run('ltl-'+str(i),cmd+['HistoricalLtl',str(gps),str(i)],left,cwd=root/'bin')
                rec['stage']='INDEPENDENT_VERIFICATION';save()
                for i in range(1,7):
                    name='ltl-'+str(i);run('verify-'+name,['python3',str(HERE/'verify_g024d.py'),str(i),str(ev/(name+'.log')),str(ev/(name+'.json'))],30)
                    result=json.loads((ev/(name+'.json')).read_text());need(result['status']=='PASS_SCOPED_LTL_FORMULA','verification status');rec['formulas'].append(result);save()
                rec['stage']='CLI_DIAGNOSTICS';rec['cli']=[];save()
                # Separate diagnostic routes; failure/ignored output is evidence, not satisfaction.
                cli=['java','-Djava.awt.headless=true','-Xmx1024m','-jar',str(root/'bin'/'ModelChecker.jar')]
                suffix=['-g','-s','bfs','-a','none','-r','0',str(gps)]
                for name,args in [('ctl-control',['-ctl','AG !twoLeaders']),('ltl-temporal',['-ctl','AG !twoLeaders','-ltl','F hasLeader']),('ltl-constant',['-ctl','AG !twoLeaders','-ltl','false'])]:
                    log=ev/('cli-'+name+'.log')
                    with log.open('wb') as f:
                        try:rc=subprocess.run(cli+args+suffix,stdout=f,stderr=subprocess.STDOUT,timeout=30,cwd=root/'bin').returncode
                        except subprocess.TimeoutExpired:rc=None
                    rec['cli'].append({'probe':name,'exit':rc,'timeout':rc is None,'log_sha256':sha(log),'qualification':'DIAGNOSTIC_ONLY_REQUIRES_REVIEW'});save()
            finally:
                after=inventory(gps);(ev/'grammar-after.json').write_text(json.dumps(after,indent=2,sort_keys=True)+'\n');rec['grammar_unchanged']=before==after;save()
            need(rec['grammar_unchanged'],'grammar changed');rec.update(status='PASS_SCOPED_HISTORICAL_LTL_CAMPAIGN',stage='COMPLETE');save()
    except Exception as e:
        rec['error']=str(e);save();print(json.dumps(rec,indent=2));raise
    print(json.dumps({**{k:v for k,v in rec.items() if k!='formulas'},'formulas':[{k:f[k] for k in ['index','formula','verdict','status','log_sha256']} for f in rec['formulas']]},indent=2))
if __name__=='__main__':main()
