#!/usr/bin/env python3
"""G03.4c modern native CTL campaign; exact archives, post-native reference comparison."""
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
from modern_classpath import resolve_probe_classpath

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
    parser.add_argument('--archive', type=Path, help='Offline exact distribution')
    parser.add_argument('--grammar', type=Path, help='Offline exact grammar')
    args = parser.parse_args()
    evidence = args.evidence.resolve()
    evidence.mkdir(parents=True, exist_ok=True)
    receipt = {'profile':'G03.4c','status':'INCOMPLETE','stage':'PIN_VALIDATION','attempts':[],
               'run':{k:os.getenv(k) for k in ('GITHUB_SHA','GITHUB_RUN_ID','GITHUB_RUN_ATTEMPT','ImageVersion')}}
    def save():
        (evidence/'native-ctl-receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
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
        _,size,sha,urls=qualify.PROFILES['8_0_0']
        binary_pin=validate_pin({'bytes':size,'sha256':sha})
        receipt['expected_inputs']={'binary':binary_pin,'grammar':grammar_pin}
        receipt['stage']='ACQUISITION';save()
        with tempfile.TemporaryDirectory(prefix='g034c-') as td:
            work=Path(td)
            binary=acquire('binary',args.archive,urls,binary_pin,work)
            grammar_zip=acquire('grammar',args.grammar,[GRAMMAR_URL],grammar_pin,work)
            receipt['stage']='RUNTIME_REQUALIFICATION';save()
            rc=run('runtime-requalification',['python3',str(HERE/'qualify.py'),'--version','8_0_0','--archive',str(binary),'--evidence',str(evidence/'runtime')],180)
            if rc:raise RuntimeError('G02.1 requalification failed')
            receipt['stage']='EXTRACTION';save()
            root=extract(binary,work/'bin','groove-8_0_0',250*1024*1024)
            gps=extract(grammar_zip,work/'grammar','leader-election.gps',1024*1024)
            before=inventory(gps)
            if set(before)!=GRAMMAR_NAMES:raise RuntimeError('Grammar file inventory mismatch')
            (evidence/'grammar-inventory.json').write_text(json.dumps(before,indent=2,sort_keys=True)+'\n')
            shutil.copyfile(gps/'system.properties',evidence/'original-system.properties')
            receipt['stage']='CLASSPATH_ADMISSION';save()
            # Match the distributed CLI manifest rather than adding arbitrary lib versions.
            _,mf=qualify.manifest(root/'bin'/'Generator.jar')
            manifest_paths=resolve_probe_classpath(root,mf)
            cp=list(map(str,manifest_paths))
            receipt['probe_classpath']=[{'path':x.relative_to(root.resolve()).as_posix(),**qualify.fingerprint(x)} for x in manifest_paths]
            save()
            receipt['stage']='COMPILE';save()
            classes=work/'classes';classes.mkdir()
            rc=run('javac',['javac','-encoding','UTF-8','-cp',os.pathsep.join(cp),'-d',str(classes),str(HERE/'ModernAdmission.java'),str(HERE/'ModernBfs.java'),str(HERE/'ModernCtl.java')],60)
            receipt['javac_exit']=rc;save()
            if rc:
                print((evidence/'javac.log').read_text(errors='replace'))
                raise RuntimeError('Modern CTL compilation failed')
            command=['java','-Djava.awt.headless=true','-Xmx1024m','-cp',os.pathsep.join([str(classes)]+cp),'ModernCtl',str(gps)]
            try:
                receipt['stage']='BOUNDED_CONTROL';save()
                receipt['bounded_exit']=run('bounded-ctl',command+['bounded'],30,cwd=root/'bin')
                bounded=(evidence/'bounded-ctl.log').read_text(errors='replace')
                receipt['bounded_rejected']=len(re.findall(r'^CTL_REFUSED_OPEN\t[1-9]\d*$',bounded,re.M))==1 and not re.search(r'^(CTL|SAT|CTL_BEGIN|CTL_END)\t',bounded,re.M)
                print('\n'.join(bounded.splitlines()[-20:]));save()
                receipt['stage']='NATIVE_CTL';save()
                receipt['native_exit']=run('native-ctl',command+['complete'],180,cwd=root/'bin')
                log=(evidence/'native-ctl.log').read_text(errors='replace')
                print('\n'.join(log.splitlines()[-20:]));save()
                # CLI routes are diagnostics, not a substitute for full native sets.
                cli=['java','-Djava.awt.headless=true','-Xmx1024m','-jar',str(root/'bin'/'ModelChecker.jar')]
                receipt['stage']='CLI_DIAGNOSTICS';save()
                probes=[('directory', ['-ctl','EF hasLeader',str(gps)],60),
                        ('bounded-custom',['-ctl','EF hasLeader','-g','-x','bound=initial',str(gps)],30),
                        ('unsupported-ltl',['-ltl','F hasLeader',str(gps)],15)]
                receipt['cli']={}
                for name,opts,timeout in probes:
                    code=run('cli-'+name,cli+opts,timeout,cwd=root/'bin')
                    out=(evidence/('cli-'+name+'.log')).read_text(errors='replace')
                    receipt['cli'][name]={'exit':code,'argv':opts,'output_sha256':qualify.fingerprint(evidence/('cli-'+name+'.log'))['sha256'],
                        'reported_verdict_lines':[l.strip() for l in out.splitlines() if re.search(r':\s*(satisfied|violated)\s*$',l,re.I)]}
                    print(name+'\n'+'\n'.join(out.splitlines()[-30:]));save()
            finally:
                after=inventory(gps)
                receipt['grammar_unchanged']=before==after
                (evidence/'grammar-after-inventory.json').write_text(json.dumps(after,indent=2,sort_keys=True)+'\n')
                save()
            receipt['stage']='REFERENCE_COMPARISON';save()
            receipt['verification_exit']=run('ctl-comparison',['python3',str(HERE/'inspect_modern_ctl.py'),str(evidence/'native-ctl.log'),str(evidence/'ctl-comparison.json')],60)
            print((evidence/'ctl-comparison.log').read_text(errors='replace'))
            if (evidence/'ctl-comparison.json').is_file():
                result=json.loads((evidence/'ctl-comparison.json').read_text())
                receipt['comparison']={k:v for k,v in result.items() if k!='cells'}
            save()
            if receipt['native_exit'] or receipt['verification_exit'] or not receipt['grammar_unchanged']:
                raise RuntimeError('Native CTL closure, set comparison or immutable grammar failed; preserve discrepancies')
            if receipt['bounded_exit'] or not receipt['bounded_rejected']:
                receipt['stage']='BOUNDED_CONTROL'
                raise RuntimeError('Bounded CTL refusal not established')
            # A CLI return code or printed verdict is not a closed-model certificate.
            # Require all diagnostic executions to finish, leave outcome qualification to artifact review.
            if any(x['exit']==124 for x in receipt['cli'].values()):
                receipt['stage']='CLI_DIAGNOSTICS'
                raise RuntimeError('CLI diagnostic timed out')
            receipt.update(status='PASS_SCOPED_CTL_PENDING_INDEPENDENT_ARTIFACT_REVIEW',stage='COMPLETE')
    except Exception as exc:
        receipt.update(status='FAILED_'+receipt['stage'],error=str(exc))
    finally:
        save(); print(json.dumps(receipt,indent=2,sort_keys=True))
    return 0 if receipt['status']=='PASS_SCOPED_CTL_PENDING_INDEPENDENT_ARTIFACT_REVIEW' else 1


if __name__=='__main__':raise SystemExit(main())
