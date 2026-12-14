#!/usr/bin/env python3
"""G02.3e: requalify G02.2 then run built-in BFS and strict closure comparison."""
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
GRAMMAR_SHA = 'a2a1f146c3d689001d96f02acd9fa468658520a2a6ca57e754bd331b3ec5ce71'
GRAMMAR_URL = 'https://raw.githubusercontent.com/nl-utwente-groove/nl-utwente-groove.github.io/69cd2db92679c5378eeb5e199372d1e265c1cd95/grammars/leader-election.gps.zip'
GRAMMAR_NAMES = {'add-proc.gpr','create-msg.gpr','del-proc.gpr','discard.gpr','discard2.gpr','first-proc.gpr','forward.gpr','hasLeader.gpr','hasMsg.gpr','leader.gpr','start-4.gst','start.gst','system.properties','twoLeaders.gpr','type.gty'}


def validate_pin(expected):
    if (set(expected) != {'bytes', 'sha256'} or
            type(expected['bytes']) is not int or expected['bytes'] <= 0 or
            not isinstance(expected['sha256'], str) or
            re.fullmatch(r'[0-9a-f]{64}', expected['sha256']) is None):
        raise ValueError('Malformed expected archive fingerprint: '+repr(expected))
    return expected


def compare_fingerprints(observed, expected):
    validate_pin(expected)
    return observed == expected


def validate_grammar_pin():
    expected = validate_pin({'bytes': 8139, 'sha256': GRAMMAR_SHA})
    # This prior G01 evidence record is independent of the G02.2 transcription.
    reference = json.loads((HERE/'historical-leader-election-reference-results.json').read_text())
    if expected['sha256'] != reference['grammarSHA256']:
        raise ValueError('Grammar pin disagrees with G01 reference evidence')
    return expected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evidence', type=Path, required=True)
    parser.add_argument('--source', choices=['auto','sourceforge','repository'], default='auto')
    parser.add_argument('--archive', type=Path, help='Offline exact distribution')
    parser.add_argument('--grammar', type=Path, help='Offline exact grammar')
    args = parser.parse_args()
    evidence = args.evidence.resolve()
    evidence.mkdir(parents=True, exist_ok=True)
    receipt = {'profile':'G02.3e','status':'INCOMPLETE','stage':'PIN_VALIDATION','attempts':[],
               'run':{k:os.getenv(k) for k in ('GITHUB_SHA','GITHUB_RUN_ID','GITHUB_RUN_ATTEMPT','ImageVersion')}}
    def save():
        (evidence/'closure-receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
    def run(name,argv,timeout,cwd=None):
        with (evidence/(name+'.log')).open('wb') as log:
            try:
                code=subprocess.run(argv,stdout=log,stderr=subprocess.STDOUT,timeout=timeout,cwd=cwd,check=False).returncode
            except subprocess.TimeoutExpired:
                log.write(b'\nTIMEOUT\n');code=124
        return code
    def acquire(name,local,urls,expected,work,fallback=None):
        validate_pin(expected)
        def accept(p,source):
            observed=qualify.fingerprint(p)
            ok=compare_fingerprints(observed,expected)
            receipt['attempts'].append({'input':name,'source':source,'expected':expected,'observed':observed,'accepted':ok})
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
        grammar_pin=validate_grammar_pin()
        _,size,sha,urls=qualify.PROFILES['5_7_0']
        binary_pin=validate_pin({'bytes':size,'sha256':sha})
        receipt['expected_inputs']={'binary':binary_pin,'grammar':grammar_pin}
        receipt['stage']='ACQUISITION';save()
        with tempfile.TemporaryDirectory(prefix='g023e-') as td:
            work=Path(td)
            binary=acquire('binary',args.archive,urls if args.source!='repository' else [],binary_pin,work,qualify.FALLBACK if args.source!='sourceforge' else None)
            grammar_zip=acquire('grammar',args.grammar,[GRAMMAR_URL],grammar_pin,work)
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
            rc=run('javac',['javac','-encoding','UTF-8','-cp',os.pathsep.join(cp),'-d',str(classes),str(HERE/'HistoricalAdmission.java'),str(HERE/'HistoricalNacDiagnostic.java'),str(HERE/'HistoricalBfs.java')],60)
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
            receipt['nac_diagnostic_complete']=log.splitlines().count('NAC_C03_DIAGNOSTIC_COMPLETE')==1
            receipt['nac_census']=[line for line in log.splitlines() if line.startswith(('NAC_CENSUS\t','NAC_GTS_CENSUS\t','NAC_PATH_COMPARISON\t'))]
            receipt['algebra_boundary_complete']=log.splitlines().count('C04_ALGEBRA_BOUNDARY_PASS')==1
            receipt['native_exit']=rc
            if rc or not receipt['grammar_unchanged'] or len(marker)!=1:raise RuntimeError('Native admission not established; examine log and grammar diff')
            checks,applications,gts=map(int,marker[0])
            dangling=re.findall(r'^DANGLING_PROBE\t([^\r\n]+)$',log,re.M)
            expected_dangling=[
                'initial-delete\tdel-proc\traw=4\tadmitted=0',
                'delete-with-message\tdel-proc\traw=4\tadmitted=0',
                'synthetic-alias\tdel-proc\traw=2\tadmitted=0',
                'synthetic-discard2\tdiscard2\traw=1\tadmitted=0']
            alias=re.findall(r'^ALIAS_CLASS\t(.+)$',log,re.M)
            if (checks<35 or not 0<applications<=200 or gts!=4 or dangling!=expected_dangling
                    or not receipt['nac_diagnostic_complete'] or not receipt['algebra_boundary_complete']
                    or alias!=['RAW_ENDPOINT_ALIAS_BLOCKED_BY_DANGLING']):
                raise RuntimeError('Probe coverage or dangling obstruction not established')
            receipt.update(status='PASS_SCOPED_HISTORICAL_ADMISSION',checks=checks,applications=applications,
                           gts_initial_matches=gts,alias_class=alias,dangling_probes=dangling,
                           semantic_profile='original-grammar-configured-algebra-strict-dangling-C04',stage='ADMISSION_COMPLETE')
            receipt['admission_status']=receipt['status']
            receipt['status']='INCOMPLETE'
            receipt['stage']='BUILTIN_BFS';save()
            command=['java','-Djava.awt.headless=true','-Xmx1024m','-cp',os.pathsep.join([str(classes)]+cp),'HistoricalBfs',str(gps)]
            try:
                bounded_rc=run('bounded-bfs',command+['bounded'],30,cwd=root/'bin')
                receipt['bounded_exit']=bounded_rc;save()
                print((evidence/'bounded-bfs.log').read_text(errors='replace'))
                if bounded_rc:raise RuntimeError('Native early-stop negative control failed')
                native_rc=run('builtin-bfs',command+['complete'],180,cwd=root/'bin')
                receipt['bfs_exit']=native_rc;save()
                if native_rc:
                    print((evidence/'builtin-bfs.log').read_text(errors='replace')[-8000:])
                    raise RuntimeError('Native BFS incomplete or failed')
            finally:
                final_inventory=inventory(gps)
                receipt['grammar_unchanged_after_bfs']=before==final_inventory
                (evidence/'grammar-after-bfs-inventory.json').write_text(json.dumps(final_inventory,indent=2,sort_keys=True)+'\n')
                save()
            if not receipt['grammar_unchanged_after_bfs']:raise RuntimeError('Grammar inventory changed')
            receipt['stage']='CLOSURE_VERIFICATION';save()
            cmp_rc=run('closure-verification',['python3',str(HERE/'verify_g023e.py'),str(evidence/'builtin-bfs.log'),str(evidence/'bounded-bfs.log'),str(evidence/'closure-verification.json')],60)
            print((evidence/'closure-verification.log').read_text(errors='replace'))
            receipt['verification_exit']=cmp_rc
            if (evidence/'closure-verification.json').is_file():
                receipt['verification']=json.loads((evidence/'closure-verification.json').read_text())
            if cmp_rc or receipt.get('verification',{}).get('status')!='PASS_BUILTIN_BFS_CLOSURE':
                raise RuntimeError('Independent native BFS closure not established')
            receipt.update(status='PASS_SCOPED_HISTORICAL_CLOSURE',stage='COMPLETE')
    except Exception as exc:
        receipt.update(status='FAILED_'+receipt['stage'],error=str(exc))
    finally:
        save(); print(json.dumps(receipt,indent=2,sort_keys=True))
    return 0 if receipt['status']=='PASS_SCOPED_HISTORICAL_CLOSURE' else 1


if __name__=='__main__':raise SystemExit(main())
