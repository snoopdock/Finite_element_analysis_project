"""Preserve an approved research manifest from main. Never execute archive members."""
import hashlib, io, json, os, re, subprocess, sys, tempfile, time, zipfile
from pathlib import Path, PurePosixPath

def check(ok, reason):
    if not ok:
        raise ValueError(reason)

def sha(data):
    return hashlib.sha256(data).hexdigest()

SECRET = re.compile(rb'gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,}|AKIA[A-Z0-9]{16}|sk-[A-Za-z0-9_-]{32,}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|(?:[Bb]earer|[Bb]asic) [A-Za-z0-9._+/=-]{24,}|https?://[^/\s"<>]{1,80}:[^/\s"<>]{6,100}@|[?&](?:sig|X-Amz-Signature)=[A-Za-z0-9%]{12,}|@[a-zA-Z0-9.-]{2,80}\.[A-Za-z]{2,12}')
def screen(data, level=0, budget=None):
    if budget is None:
        budget = [256*1024**2]
    check(level <= 2, 'nesting')
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        names = z.namelist()
        check(names and len(set(names)) == len(names) <= 5000, 'member count')
        for member in z.infolist():
            n = member.filename
            p = PurePosixPath(n)
            check(not p.is_absolute() and '..' not in p.parts and '\\' not in n and
                  (member.external_attr >> 28) != 10, 'unsafe path')
            budget[0] -= member.file_size
            check(budget[0] >= 0, 'uncompressed size')
            content = z.read(member)
            if p.suffix == '.zip':
                screen(content, level+1, budget)
            else:
                check(p.suffix in {'.json','.jsonl','.txt','.log','.xml','.sha256','.py','.patch','.diff'} or p.name=='SHA256SUMS', 'unreviewed type')
                content.decode('utf8')
                check(b'\x00' not in content, 'binary file')
                for m in SECRET.finditer(content):
                    if m[0].startswith(b'@') and (m[0]==b'@users.noreply.github.com' or not re.search(rb'[a-zA-Z0-9._+-]',content[max(0,m.start()-1):m.start()])):
                        continue
                    raise ValueError('sensitive pattern in '+p.suffix)

def verify(row,data):
    check(len(data)==row['bytes'] and sha(data)==row['sha256'], 'digest mismatch')
    screen(data)

def gh(*args):
    return subprocess.check_output(['gh',*args])

def download(row):
    for attempt in range(3):
        try:
            return gh('api',f"repos/{os.environ['GH_REPO']}/actions/artifacts/{row['artifact']}/zip")
        except subprocess.CalledProcessError:
            if attempt==2:
                raise
            time.sleep(3)

def build(rows, out, get):
    check(rows and len({r['artifact'] for r in rows})==len(rows), 'duplicate ID')
    check(len({r['sha256'] for r in rows})==len(rows),'duplicate payload')
    for group in sorted({r['group'] for r in rows}):
        check(re.fullmatch('[A-Za-z0-9-]+',group),'bundle name')
        with zipfile.ZipFile(out/(group+'.zip'),'x') as bundle:
            for r in rows:
                if r['group']!=group:
                    continue
                check(type(r['artifact'])==int and r['artifact']>0,'ID')
                print(group,r['artifact'],flush=True)
                raw=get(r)
                verify(r,raw)
                bundle.writestr(zipfile.ZipInfo(str(r['artifact'])+'.zip'),raw)
        with zipfile.ZipFile(out/(group+'.zip')) as bundle:
            for r in rows:
                if r['group']==group:
                    check(sha(bundle.read(str(r['artifact'])+'.zip'))==r['sha256'],'round trip')
    (out/'SHA256SUMS').write_text(''.join(f'{sha(p.read_bytes())}  {p.name}\n' for p in sorted(out.iterdir())))

def publish(folder):
    check(re.fullmatch(r'[0-9][0-9_-]{7,28}',folder),'batch name')
    check(os.environ['GITHUB_REF']=='refs/heads/main','main only')
    root=Path(__file__).resolve().parent/folder
    tag='research-'+folder
    repo=os.environ['GH_REPO']
    with tempfile.TemporaryDirectory() as work:
        out=Path(work)
        for name in ['manifest.json','runs.md','README.md']:
            (out/name).write_bytes((root/name).read_bytes())
        rows=json.loads((out/'manifest.json').read_bytes())
        build(rows,out,download)
        assets={p.name:'sha256:'+sha(p.read_bytes()) for p in out.iterdir()}
        head=os.environ['GITHUB_SHA']
        body=f'Experimental evidence for {folder}. See README.md and runs.md. This snapshot grants no production approval. Archive commit {head}.'
        gh('release','create',tag,'--target',head,'--draft','--prerelease','--latest=false',
           '--title','Research evidence '+folder,'--notes',body,*map(str,sorted(out.iterdir())))
        info,=[x for x in json.loads(gh('api',f'repos/{repo}/releases?per_page=100')) if x['tag_name']==tag and x['target_commitish']==head]
        check(info['draft'] and {a['name']:a.get('digest') for a in info['assets']}==assets,'draft asset digests')
        release=json.loads(gh('api','-X','PATCH',f"repos/{repo}/releases/{info['id']}",'-F','draft=false','-f','make_latest=false'))
        check(not release['draft'] and release['prerelease'] and {a['name']:a['digest'] for a in release['assets']}==assets,'published assets')
        print(release['html_url'],len(rows),'verified archives')

if __name__=='__main__':
    publish(sys.argv[1])
