"""G03.2a-C01: exact modern distribution classpath admission."""
from pathlib import Path


CORE_PATH = 'lib/groove-8.0.0.jar'


def resolve_probe_classpath(root: Path, manifest: dict) -> list[Path]:
    """Resolve only the distributed Generator manifest's entries, in order."""
    root = root.resolve()
    tokens = manifest.get('Class-Path', '').split()
    if not tokens:
        raise RuntimeError('Empty Generator manifest classpath')
    paths = [(root / 'bin' / token).resolve() for token in tokens]
    if any(not path.is_relative_to(root) or not path.is_file() for path in paths):
        raise RuntimeError('Manifest classpath entry missing or outside distribution')
    if len(set(paths)) != len(paths):
        raise RuntimeError('Duplicate resolved manifest classpath entry')
    core = root / CORE_PATH
    if core not in paths:
        raise RuntimeError('Pinned modern core JAR absent in manifest classpath: ' + CORE_PATH)
    return paths
