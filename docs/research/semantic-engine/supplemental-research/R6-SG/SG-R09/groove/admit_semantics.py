#!/usr/bin/env python3
"""G03.2b: bounded native compatibility probes on independent synthetic grammars."""
import argparse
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
from modern_semantics_fixtures import generate, check_fixtures, CASES

HERE = Path(__file__).resolve().parent
EXPECTED = {'bytes': 40844507, 'sha256': 'faf6e67488dacb7b553c7b2ea49a4d3f02d5cba3617d78de90bd66a9c940b152'}
CASE_NAMES = {
    'old-default','current-default','old-legacy-none','old-legacy-spo','old-legacy-dpo',
    'current-legacy-dpo','old-stale-parallel','old-explicit-dpo','explicit-old-default',
    'repeated-repair','regex-repair-true','regex-repair-false','regex-repair-banana',
    'rule-repair','dangling-property-SPO_SIMPLE','dangling-property-SPO_MULTI',
    'dangling-property-DPO','numbering','gxl-simple','gxl-multi',
    'bundle-2-2-false','bundle-2-2-true','bundle-2-1-false','bundle-2-1-true',
    'bundle-2-3-true','bundle-2-3-false',
} | {c[0] for c in CASES}


def inventory(root):
    return {p.relative_to(root).as_posix(): qualify.fingerprint(p)
            for p in sorted(root.rglob('*')) if p.is_file()}


def extract(archive, dest):
    with zipfile.ZipFile(archive) as z:
        entries = z.infolist()
        if len(entries) != 72 or len({e.filename for e in entries}) != len(entries) or sum(e.file_size for e in entries) > 250*1024*1024:
            raise RuntimeError('Distribution ZIP inventory mismatch')
        for e in entries:
            p = PurePosixPath(e.filename)
            if p.is_absolute() or '..' in p.parts or '\\' in e.filename or not p.parts or p.parts[0] != 'groove-8_0_0' or stat.S_ISLNK(e.external_attr >> 16):
                raise RuntimeError('Unsafe distribution entry '+e.filename)
        if z.testzip() is not None:
            raise RuntimeError('Distribution ZIP CRC failure')
        z.extractall(dest)
    return dest/'groove-8_0_0'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evidence', required=True, type=Path)
    parser.add_argument('--archive', type=Path, help='Exact pinned local archive only')
    args = parser.parse_args()
    evidence = args.evidence.resolve()
    evidence.mkdir(parents=True, exist_ok=True)
    receipt = {'profile':'G03.2b','stage':'PIN_VALIDATION','status':'INCOMPLETE',
               'run':{k:os.getenv(k) for k in ('GITHUB_SHA','GITHUB_RUN_ID','GITHUB_RUN_ATTEMPT','ImageVersion')},
               'expected_binary':EXPECTED,'expected_cases':sorted(CASE_NAMES)}
    def save():
        (evidence/'semantics-receipt.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
    def stage(name):
        receipt['stage']=name
        save()
    def run(name, argv, seconds, cwd=None):
        path=evidence/(name+'.log')
        with path.open('wb') as log:
            try:
                code=subprocess.run(argv,stdout=log,stderr=subprocess.STDOUT,timeout=seconds,cwd=cwd,check=False).returncode
            except subprocess.TimeoutExpired:
                log.write(b'\nTIMEOUT\n')
                code=124
        receipt[name+'_exit']=code
        save()
        if code:
            print(path.read_text(errors='replace'))
            raise RuntimeError(name+' failed with exit '+str(code))
    save()
    try:
        _, size, sha, urls=qualify.PROFILES['8_0_0']
        if {'bytes':size,'sha256':sha} != EXPECTED:
            raise RuntimeError('Frozen qualification pin mismatch')
        with tempfile.TemporaryDirectory(prefix='g032b-') as td:
            work=Path(td)
            stage('ACQUISITION')
            if args.archive is not None:
                archive=args.archive.resolve()
            else:
                archive=work/'distribution.zip'
                # Exact release only; no substitute URL or alternate version.
                url='https://github.com/nl-utwente-groove/code/releases/download/release-8_0_0/groove-8_0_0-bin.zip'
                if url not in urls:
                    raise RuntimeError('Release URL not in qualification profile')
                run('download',['curl','--fail','--location','--silent','--show-error','--proto','=https','--proto-redir','=https','--connect-timeout','20','--max-time','120','--max-filesize',str(size+1024),'--output',str(archive),url],135)
            receipt['observed_binary']=qualify.fingerprint(archive)
            save()
            if receipt['observed_binary']!=EXPECTED:
                raise RuntimeError('Exact binary fingerprint mismatch')
            stage('RUNTIME_REQUALIFICATION')
            run('runtime-requalification',['python3',str(HERE/'qualify.py'),'--version','8_0_0','--archive',str(archive),'--evidence',str(evidence/'runtime')],180)
            stage('EXTRACTION')
            root=extract(archive,work/'dist')
            stage('CLASSPATH_ADMISSION')
            _,mf=qualify.manifest(root/'bin'/'Generator.jar')
            paths=resolve_probe_classpath(root,mf)
            cp=os.pathsep.join(map(str,paths))
            receipt['classpath']=[{'path':p.relative_to(root.resolve()).as_posix(),**qualify.fingerprint(p)} for p in paths]
            stage('FIXTURE_GENERATION')
            fixtures=work/'fixtures'
            generate(fixtures)
            if check_fixtures(fixtures)!=len(CASES):
                raise RuntimeError('Fixture census mismatch')
            before=inventory(fixtures)
            (evidence/'fixture-before.json').write_text(json.dumps(before,indent=2,sort_keys=True)+'\n')
            shutil.copytree(fixtures,evidence/'fixture-inputs')
            stage('COMPILE')
            classes=work/'classes'
            classes.mkdir()
            run('javac',['javac','-encoding','UTF-8','-cp',cp,'-d',str(classes),str(HERE/'ModernSemantics.java')],60)
            stage('NATIVE')
            try:
                run('native',['java','-Djava.awt.headless=true','-Xmx1024m','-cp',str(classes)+os.pathsep+cp,'ModernSemantics',str(fixtures)],180,cwd=root/'bin')
            finally:
                after=inventory(fixtures)
                (evidence/'fixture-after.json').write_text(json.dumps(after,indent=2,sort_keys=True)+'\n')
                receipt['fixture_inputs_unchanged']={k:v for k,v in after.items() if '.gps/' in k}==before
                receipt['generated_roundtrip_files']={k:v for k,v in after.items() if k not in before}
                for name in ('simple.gxl','multi.gxl'):
                    if (fixtures/name).is_file():
                        shutil.copyfile(fixtures/name,evidence/name)
                save()
            stage('RECEIPT_VALIDATION')
            log=(evidence/'native.log').read_text(errors='replace')
            print(log)
            cases=re.findall(r'^CASE\t([^\t]+)\t([^\r\n]+)$',log,re.M)
            receipt['case_results']=dict(cases)
            receipt['diagnostics']=[v for v in log.splitlines() if v.startswith('DIAGNOSTIC\t')]
            marker=re.findall(r'^G03\.2b_PASS\tcases=(\d+)\tchecks=(\d+)\tapplications=(\d+)$',log,re.M)
            save()
            if len(cases)!=len(CASE_NAMES) or set(dict(cases))!=CASE_NAMES or len(marker)!=1 or not receipt['fixture_inputs_unchanged']:
                raise RuntimeError('Exact case coverage or immutable fixture contract not established')
            count,checks,apps=map(int,marker[0])
            if count!=len(CASE_NAMES) or checks<count or apps!=sum(c[-1] for c in CASES) or apps>200:
                raise RuntimeError('Native coverage counter mismatch')
            receipt.update(status='PASS_SCOPED_COMPATIBILITY_DISCRIMINATORS',stage='COMPLETE',cases=count,checks=checks,applications=apps)
    except Exception as exc:
        receipt.update(status='FAILED_'+receipt['stage'],error=str(exc))
    finally:
        save()
        print(json.dumps(receipt,indent=2,sort_keys=True))
    return 0 if receipt['status']=='PASS_SCOPED_COMPATIBILITY_DISCRIMINATORS' else 1


if __name__=='__main__':
    raise SystemExit(main())
