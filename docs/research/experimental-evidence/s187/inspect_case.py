"""Read one case directly from a verified S1.87 release bundle. No extraction."""
import io
import json
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from review import digest, require, hashlib

HERE=Path(__file__).parent
manifest=json.loads((HERE.parent/'2026-12-30_87'/'manifest.json').read_bytes())
cases=json.loads((HERE/'cases.json').read_bytes())['rows']


def read(bundle,number,member):
    info,=[a for a in manifest if a['artifact']==number]
    with zipfile.ZipFile(bundle) as outer:
        blob=outer.read(str(number)+'.zip')
    require(hashlib.sha256(blob).hexdigest()==info['sha256'],'archive digest')
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        return z.read(member)


def export(bundle,key):
    summary=cases[key]
    yield dict(id=key,summary=summary)
    xml=ET.fromstring(read(bundle,summary['artifact'],'results.xml'))
    test,=[t for t in xml.iter('testcase') if t.get('file')+'::'+t.get('name')==key]
    failure=test.find('failure').text
    require(hashlib.sha256(failure.encode()).hexdigest()==summary['junit']['failure_sha256'],'failure digest')
    yield dict(original_failure=failure)
    phases=[summary['historical'],'current','inner']
    if 'residual' in summary:
        phases.append('residual')
    if summary['route']=='fault':
        phases.append('fault')
    if '/' in summary['route']:
        phases.append(summary['route'].split('/')[0])
    for phase,pin in zip(phases,summary['trace_digests'],strict=True):
        number={'fault':18252206858,'residual':18251581427,'alias':18251805437,'exact':18249789835}.get(phase,18251226582)
        run=json.loads(read(bundle,number,phase+'.json'),parse_constant=lambda v: {'nonfinite_float':v})
        row=run['rows'][summary['route'].split('/')[1] if phase in ('alias','exact') else key]
        require(digest(row)==pin,'row digest')
        yield dict(phase=phase,commit=run['commit'],tree=run['tree'],data={k:v for k,v in row.items() if k!='events'})
        for ordinal,(path,line,status,*witness) in enumerate(row.get('events',[])):
            source=run['sources'][path]
            yield dict(phase=phase,ordinal=ordinal,path=path,blob=source['blob'],line=line,
                       predicate=source['sites'].get(str(line)),status=status,witness=witness)


if __name__=='__main__':
    for record in export(sys.argv[1],sys.argv[2]):
        print(json.dumps(record,allow_nan=False))
