#!/usr/bin/env python3
"""G02.1: pinned distribution and CLI smoke qualification, not grammar verification."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import tempfile
import zipfile

PROFILES = {
    '5_7_0': (8, 32988998, 'c8f879793d0936543963bb849ffc82109cfc6c796c115a42f79db4c50a50bd93', [
        'https://downloads.sourceforge.net/project/groove/groove/5.7.0/groove-5_7_0-bin.zip',
        'https://sourceforge.net/projects/groove/files/groove/5.7.0/groove-5_7_0-bin.zip/download']),
    '8_0_0': (21, 40844507, 'faf6e67488dacb7b553c7b2ea49a4d3f02d5cba3617d78de90bd66a9c940b152', [
        'https://github.com/nl-utwente-groove/code/releases/download/release-8_0_0/groove-8_0_0-bin.zip']),
}
FALLBACK = Path(__file__).resolve().parent / 'vendor' / 'groove-5_7_0-bin.zip'


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def fingerprint(path):
    return {'bytes': path.stat().st_size, 'sha256': digest(path)}


def manifest(jar):
    with zipfile.ZipFile(jar) as z:
        raw = z.read('META-INF/MANIFEST.MF').decode('utf-8')
    unfolded = re.sub(r'\r?\n ', '', raw)
    return raw, dict(line.split(': ', 1) for line in unfolded.splitlines() if ': ' in line)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--version', choices=PROFILES, required=True)
    p.add_argument('--source', choices=['auto', 'sourceforge', 'repository'], default='auto')
    p.add_argument('--archive', type=Path, help='Local original ZIP for offline testing only')
    p.add_argument('--evidence', type=Path, required=True)
    args = p.parse_args()
    ev = args.evidence.resolve()
    ev.mkdir(parents=True, exist_ok=True)
    java, size, sha, urls = PROFILES[args.version]
    expected = {'bytes': size, 'sha256': sha}
    receipt = {'profile': 'G02.1', 'version': args.version, 'expected': expected,
               'java_major_required': java, 'source_policy': args.source, 'attempts': [],
               'checks': {}, 'status': 'INCOMPLETE', 'run': {k: os.environ.get(k) for k in
               ('GITHUB_SHA', 'GITHUB_RUN_ID', 'GITHUB_RUN_ATTEMPT', 'RUNNER_OS', 'RUNNER_ARCH', 'ImageOS', 'ImageVersion')}}
    stage = 'ACQUISITION'
    def save():
        (ev / 'receipt.json').write_text(json.dumps(receipt, indent=2, sort_keys=True) + '\n')
    def command(name, argv, seconds, cwd=None):
        try:
            r = subprocess.run(argv, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                               text=True, errors='replace', timeout=seconds, check=False)
            (ev / (name + '.log')).write_text(r.stdout)
            return r.returncode, r.stdout
        except subprocess.TimeoutExpired as e:
            out = e.stdout or b''
            if isinstance(out, bytes):
                out = out.decode('utf-8', 'replace')
            (ev / (name + '.log')).write_text(out + '\nTIMEOUT\n')
            return 124, out
    def admit(path, source):
        observed = fingerprint(path)
        receipt['attempts'].append({'source': source, 'observed': observed, 'accepted': observed == expected})
        save()
        return observed == expected
    save()
    try:
        with tempfile.TemporaryDirectory(prefix='groove-g021-') as td:
            work = Path(td)
            archive = None
            if args.archive is not None:
                if admit(args.archive, 'local-upload'):
                    archive = args.archive.resolve()
            else:
                remote = args.version != '5_7_0' or args.source != 'repository'
                if remote:
                    for i, url in enumerate(urls):
                        candidate = work / ('download-' + str(i) + '.zip')
                        code, _ = command('download-' + str(i), ['curl', '--fail', '--location', '--silent', '--show-error',
                            '--proto', '=https', '--proto-redir', '=https', '--connect-timeout', '20', '--max-time', '120',
                            '--max-filesize', str(size + 1024), '--output', str(candidate), '--write-out',
                            'HTTP %{http_code}; bytes %{size_download}\n', url], 135)
                        receipt['attempts'].append({'url': url, 'curl_exit': code})
                        if code == 0 and candidate.is_file() and admit(candidate, url):
                            archive = candidate
                            break
                        save()
                if archive is None and args.version == '5_7_0' and args.source in ('auto', 'repository'):
                    if FALLBACK.is_file() and admit(FALLBACK, 'repository-vendor'):
                        archive = FALLBACK
                    elif not FALLBACK.is_file():
                        receipt['attempts'].append({'source': 'repository-vendor', 'available': False})
            if archive is None:
                raise RuntimeError('No exact pinned archive; inspect attempts. No unverified binary executed.')
            receipt['checks']['archive_identity'] = True
            stage = 'ZIP_INTEGRITY'
            with zipfile.ZipFile(archive) as z:
                names = z.infolist()
                if len({x.filename for x in names}) != len(names):
                    raise RuntimeError('Duplicate ZIP entry')
                if sum(x.file_size for x in names) > 250 * 1024 * 1024:
                    raise RuntimeError('ZIP expansion limit')
                for x in names:
                    path = PurePosixPath(x.filename)
                    if (path.is_absolute() or '..' in path.parts or '\\' in x.filename or
                            not path.parts or path.parts[0] != 'groove-' + args.version or
                            stat.S_ISLNK(x.external_attr >> 16)):
                        raise RuntimeError('Unsafe ZIP entry: ' + x.filename)
                if z.testzip() is not None:
                    raise RuntimeError('ZIP CRC failure')
                receipt['checks']['zip_entries'] = len(names)
                (ev / 'zip-inventory.json').write_text(json.dumps([
                    {'path': x.filename, 'bytes': x.file_size, 'crc32': format(x.CRC, '08x')} for x in names], indent=2))
                z.extractall(work / 'distribution')
            root = work / 'distribution' / ('groove-' + args.version)
            stage = 'JAR_INVENTORY'
            jars = sorted(root.rglob('*.jar'))
            (ev / 'jar-inventory.json').write_text(json.dumps([
                {'path': str(j.relative_to(root)), **fingerprint(j)} for j in jars], indent=2))
            missing = {}
            for name in ('Generator', 'ModelChecker'):
                jar = root / 'bin' / (name + '.jar')
                raw, attrs = manifest(jar)
                (ev / (name + '-manifest.txt')).write_text(raw)
                expected_main = ('groove.' if java == 8 else 'nl.utwente.groove.') + name
                if attrs.get('Main-Class') != expected_main:
                    raise RuntimeError('Unexpected CLI main class: ' + str(attrs.get('Main-Class')))
                missing[name] = [x for x in attrs.get('Class-Path', '').split() if not (jar.parent / x).is_file()]
            receipt['checks']['missing_cli_manifest_paths'] = missing
            known = ['../lib/junit-4_8_2.jar'] if java == 8 else []
            if any(set(v) - set(known) for v in missing.values()):
                raise RuntimeError('Unexpected missing manifest classpath entries')
            stage = 'JAVA_RUNTIME'
            code, out = command('java-version', ['java', '-XshowSettings:properties', '-version'], 30)
            match = re.search(r'^\s*java\.specification\.version\s*=\s*(\S+)', out, re.M)
            if code or not match or match[1] != ('1.8' if java == 8 else '21'):
                raise RuntimeError('Incorrect Java major; inspect java-version.log')
            receipt['checks']['java_specification_version'] = match[1]
            stage = 'CLI_SMOKE'
            for name in ('Generator', 'ModelChecker'):
                code, out = command(name + '-help', ['java', '-Djava.awt.headless=true', '-jar',
                    str(root / 'bin' / (name + '.jar')), '-h'], 60, cwd=root / 'bin')
                tokens = ['Usage:', name, 'grammar'] if name == 'Generator' else ['Usage:', name, '-ctl']
                if java == 8 and name == 'ModelChecker':
                    tokens.append('-ltl')
                if java == 21 and name == 'Generator':
                    tokens.append('-x')
                receipt['checks'][name] = {'exit': code, 'expected_help_tokens': tokens,
                                           'all_tokens_present': all(t in out for t in tokens)}
                if code or not all(t in out for t in tokens):
                    raise RuntimeError(name + ' CLI smoke failed')
            receipt['status'] = 'PASS_SCOPED_CLI_WITH_KNOWN_DEPENDENCY_GAP' if any(missing.values()) else 'PASS_SCOPED_CLI'
            receipt['scope_limit'] = 'No grammar import, graph rewrite, full dependency closure, model checking or historical development-build identity qualified.'
    except Exception as e:
        receipt['status'] = 'FAILED_' + stage
        receipt['error'] = str(e)
    finally:
        save()
        print(json.dumps(receipt, indent=2, sort_keys=True))
    return 0 if receipt['status'].startswith('PASS_SCOPED_CLI') else 1


if __name__ == '__main__':
    raise SystemExit(main())
