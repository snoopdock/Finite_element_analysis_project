#!/usr/bin/env python3
"""Independent minimal G03.2b fixtures, not a migrated leader-election grammar."""
from pathlib import Path
import xml.etree.ElementTree as ET

# Frozen source-derived expectations. Each fixture has one active rule.
CASES = (
    ('overlap-spo', 'SPO-multi', 'faithful', 'overlap', 1, 1),
    ('overlap-dpo', 'DPO', 'faithful', 'overlap', 1, 0),
    ('overlap-dpo-positive', 'DPO', 'faithful', 'overlap', 2, 2),
    ('regex-faithful', 'DPO', 'faithful', 'regex', 1, 0),
    ('regex-sloppy', 'DPO', 'sloppy', 'regex', 1, 1),
    ('regex-faithful-positive', 'DPO', 'faithful', 'regex', 2, 2),
    ('regex-spo', 'SPO-simple', 'faithful', 'regex', 1, 1),
)


def gxl(name, role, count, edges):
    root = ET.Element('gxl', xmlns='http://www.gupro.de/GXL/gxl-1.0.dtd')
    graph = ET.SubElement(root, 'graph', id=name, role=role, edgeids='false', edgemode='directed')
    ET.SubElement(ET.SubElement(graph, 'attr', name='$version'), 'string').text = 'curly'
    for i in range(count):
        ET.SubElement(graph, 'node', id=f'n{i}')
    for a, label, b in edges:
        edge = ET.SubElement(graph, 'edge', {'from': f'n{a}', 'to': f'n{b}'})
        ET.SubElement(ET.SubElement(edge, 'attr', name='label'), 'string').text = label
    ET.indent(root)
    return ET.tostring(root, encoding='utf-8', xml_declaration=True) + b'\n'


def types(labels):
    return [(i, 'type:' + label, i) for i, label in enumerate(labels)]


def generate(base):
    base = Path(base)
    base.mkdir(parents=True, exist_ok=True)
    for name, sem, regex, kind, n, expected in CASES:
        gps = base / (name + '.gps')
        gps.mkdir()
        (gps/'system.properties').write_text(
            'grammarVersion=3.12\n'
            'grooveVersion=8.0.0\n'
            f'semantics={sem}\nregExpMatching={regex}\n'
            'checkDangling=false\ninjective=false\nuseStoredNodeIDs=true\n'
            'startGraph=start\ntypeGraph=type\n', encoding='utf-8')
        if kind == 'overlap':
            host_labels = ['A','B'] * n
            host_edges = types(host_labels) + [(2*i, 'a', 2*i+1) for i in range(n)]
            rule_labels = ['A','B','A','B']
            rule_edges = types(rule_labels) + [(0,'del:a',1),(2,'a',3)]
            type_labels = ['A','B']
            type_edges = types(type_labels) + [(0,'a',1)]
        else:
            host_labels = ['A','A']
            host_edges = types(host_labels) + [(0,'a' if n == 1 else f'mult={n}:a',1)]
            rule_labels = ['A','A']
            rule_edges = types(rule_labels) + [(0,'del:a',1),(0,'a+',1)]
            type_labels = ['A']
            type_edges = types(type_labels) + [(0,'a',0)]
        (gps/'start.gst').write_bytes(gxl('start','graph',len(host_labels),host_edges))
        (gps/'probe.gpr').write_bytes(gxl('probe','rule',len(rule_labels),rule_edges))
        (gps/'type.gty').write_bytes(gxl('type','type',len(type_labels),type_edges))
    return [case[0] for case in CASES]


def check_fixtures(base):
    """Check graph document structure, declared roles and all endpoint references."""
    ns = {'g':'http://www.gupro.de/GXL/gxl-1.0.dtd'}
    for name, sem, regex, kind, n, expected in CASES:
        folder = Path(base)/(name+'.gps')
        if {p.name for p in folder.iterdir()} != {'system.properties','start.gst','probe.gpr','type.gty'}:
            raise ValueError('fixture file inventory '+name)
        props = dict(line.split('=',1) for line in (folder/'system.properties').read_text().splitlines())
        if props['semantics'] != sem or props['regExpMatching'] != regex or props['grammarVersion'] != '3.12':
            raise ValueError('fixture profile '+name)
        for file, role in [('start.gst','graph'),('probe.gpr','rule'),('type.gty','type')]:
            graph = ET.parse(folder/file).find('g:graph',ns)
            if graph is None or graph.attrib['role'] != role:
                raise ValueError('fixture role '+name)
            nodes = [node.attrib['id'] for node in graph.findall('g:node',ns)]
            if not nodes or len(set(nodes)) != len(nodes):
                raise ValueError('fixture nodes '+name)
            for e in graph.findall('g:edge',ns):
                if e.attrib['from'] not in nodes or e.attrib['to'] not in nodes or e.find('g:attr/g:string',ns) is None:
                    raise ValueError('fixture incidence '+name)
    return len(CASES)
