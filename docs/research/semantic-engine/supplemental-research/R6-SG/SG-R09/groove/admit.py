#!/usr/bin/env python3
"""G02.2 historical admission. Exact archives only, bounded native probe."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import subprocess
import tempfile
import zipfile
import qualify

HERE = Path(__file__).resolve().parent
GRAMMAR_SHA = 'a2a1f146c3d689001d96f02acd9fa468520a2a6ca57e754bd331b3ec5ce71'
GRAMMAR_URL = 'https://raw.githubusercontent.com/nl-utwente-groove/nl-utwente-groove.github.io/69cd2db92679c5378eeb5e199372d1e265c1cd95/grammars/leader-election.gps.zip'
GRAMMAR_NAMES = {'add-proc.gpr','create-msg.gpr','del-proc.gpr','discard.gpr','discard2.gpr','first-proc.gpr','forward.gpr','hasLeader.gpr','hasMsg.gpr','leader.gpr','start-4.gst','start.gst','system.properties','twoLeaders.gpr','type.gty'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evidence', type=Path, required=True)
    parser.add_argument('--source', choices=['auto','sourceforge','repository'], default='auto')
    parser.add_argument('--archive', type=Path, help='Offline exact distribution')
    parser.add_argument('--grammar', type=Path, help='Offline exact grammar')
    args = parser.parse_args()
    evidence = args.evidence.resolve()
    evidence.mkdir(parents=True, exist_ok=True)
    receipt = {'profile':'G02.2','status':'INCOMPLETE','stage':'ACQUISITION','attempts':[],
               'run':{k:os.getenv(k) for k in ('GITHUB_SHA','GITHUB_RUN_ID','GITHUB_RUN_ATTEMPT','ImageVersion')}}
    def save():
        (evidence/'admission-receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
    def run(name,argv,timeout,cwd=None):
        with (evidence/(name+'.log')).open('wb') as log:
            try:
                code=subprocess.run(argv,stdout=log,stderr=subprocess.STDOUT,timeout=timeout,cwd=cwd,check=False).returncode
            except subprocess.TimeoutExpired:
                log.write(b'\nTIMEOUT\n');code=124
        return code
    def acquire(name,local,urls,expected,work,fallback=None):
        def accept(p,source):
            observed=qualify.fingerprint(p)
            ok=observed==expected
            receipt['attempts'].append({'input':name,'source':source,'observed':observed,'accepted':ok})
            save()
            return ok
        if local is not None:
            if local.is_file() and accept(local,'local-exact'):return local.resolve()
            raise RuntimeError(name+' local fingerprint mismatch')
        for i,url in enumerate(urls):
            p=work/(name+str(i)+'.zip')
            code=run(name+'-download-'+str(i),['curl','--fail','--location','--silent','--show-error','--proto','=https','--proto-redir','=https','--connect-timeout','20','--max-time','120','--max-filesize',str(expected['bytes']+1024),'--output',str(p),'--write-out','HTTP %{http_code}; bytes %{size_download}\n',url],135)
            receipt['attempts'].append({'input':name,'url':url,'curl_exit':code})
            if code==0 and p.is_file() and accept(p,url):return p
            save()
        if fallback is not None and fallback.is_file() and accept(fallback,'repository-vendor'):return fallback
        raise RuntimeError('No pinned '+name+' archive')
    def extract(path,dest,root,max_bytes):
        with zipfile.ZipFile(path) as z:
            infos=z.infolist()
            if len({x.filename for x in infos})!=len(infos) or sum(x.file_size for x in infos)>max_bytes:
                raise RuntimeError('ZIP inventory bounds')
            for x in infos:
                p=PurePosixPath(x.filename)
                if p.is_absolute() or '..' in p.parts or '\\' in x.filename or not p.parts or p.parts[0]!=root or stat.S_ISLNK(x.external_attr>>16):
                    raise RuntimeError('Unsafe ZIP path '+x.filename)
            if z.testzip() is not None:raise RuntimeError('ZIP CRC')
            z.extractall(dest)
        return dest/root
    def inventory(root):
        return {p.relative_to(root).as_posix():qualify.fingerprint(p) for p in sorted(root.rglob('*')) if p.is_file()}
    save()
    try:
        with tempfile.TemporaryDirectory(prefix='g022-') as td:
            work=Path(td)
            _,size,sha,urls=qualify.PROFILES['5_7_0']
            binary=acquire('binary',args.archive,urls if args.source!='repository' else [],{'bytes':size,'sha256':sha},work,qualify.FALLBACK if args.source!='sourceforge' else None)
            grammar_zip=acquire('grammar',args.grammar,[GRAMMAR_URL],{'bytes':8139,'sha256':GRAMMAR_SHA},work)
            receipt['stage']='RUNTIME_REQUALIFICATION';save()
            rc=run('runtime-requalification',['python3',str(HERE/'qualify.py'),'--version','5_7_0','--archive',str(binary),'--evidence',str(evidence/'runtime')],180)
            if rc:raise RuntimeError('G02.1 requalification failed')
            receipt['stage']='EXTRACTION';save()
            root=extract(binary,work/'bin','groove-5_7_0',250*1024*1024)
            gps=extract(grammar_zip,work/'grammar','leader-election.gps',1024*1024)
            before=inventory(gps)
            if set(before)!=GRAMMAR_NAMES:raise RuntimeError('Grammar file inventory mismatch')
            (evidence/'grammar-inventory.json').write_text(json.dumps(before,indent=2,sort_keys=True)+'\n')
            shutil.copyfile(gps/'system.properties',evidence/'original-system.properties')
            receipt['stage']='COMPILE';save()
            # Match the distributed CLI manifest rather than adding arbitrary lib versions.
            _,mf=qualify.manifest(root/'bin'/'Generator.jar')
            cp=[str((root/'bin'/x).resolve()) for x in mf.get('Class-Path','').split() if (root/'bin'/x).is_file()]
            if str(root/'bin'/'groove-5_7_0.jar') not in cp:raise RuntimeError('core JAR absent in manifest classpath')
            classes=work/'classes';classes.mkdir()
            rc=run('javac',['javac','-encoding','UTF-8','-cp',os.pathsep.join(cp),'-d',str(classes),str(HERE/'HistoricalAdmission.java')],60)
            if rc:raise RuntimeError('Historical Java probe compilation failed')
            receipt['stage']='NATIVE_ADMISSION';save()
            try:
                rc=run('native-admission',['java','-Djava.awt.headless=true','-Xmx1024m','-cp',os.pathsep.join([str(classes)]+cp),'HistoricalAdmission',str(gps)],180,cwd=root/'bin')
            finally:
                after=inventory(gps)
                receipt['grammar_unchanged']=before==after
                (evidence/'grammar-after-inventory.json').write_text(json.dumps(after,indent=2,sort_keys=True)+'\n')
                save()
            log=(evidence/'native-admission.log').read_text(errors='replace')
            print(log)
            marker=re.findall(r'^G02\.2_PASS\tchecks=(\d+)\tapplications=(\d+)\tGTS_initial_matches=(\d+)$',log,re.M)
            receipt['native_exit']=rc
            if rc or not receipt['grammar_unchanged'] or len(marker)!=1:raise RuntimeError('Native admission not established; examine log and grammar diff')
            checks,applications,gts=map(int,marker[0])
            if checks<35 or not 0<applications<=200 or gts!=8:raise RuntimeError('Probe coverage not established')
            receipt.update(status='PASS_SCOPED_HISTORICAL_ADMISSION',checks=checks,applications=applications,gts_initial_matches=gts,alias_class=re.findall(r'^ALIAS_CLASS\t(.+)$',log,re.M),stage='COMPLETE')
    except Exception as exc:
        receipt.update(status='FAILED_'+receipt['stage'],error=str(exc))
    finally:
        save(); print(json.dumps(receipt,indent=2,sort_keys=True))
    return 0 if receipt['status']=='PASS_SCOPED_HISTORICAL_ADMISSION' else 1


if __name__=='__main__':raise SystemExit(main())
