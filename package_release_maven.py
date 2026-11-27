"""Package the tested Android embedding with the matching published engine."""
from pathlib import Path
import hashlib
import json
import zipfile

ROOT = Path(__file__).parent
CACHE = Path(r'C:\Users\12809\.gradle\caches\modules-2\files-2.1\io.flutter')
OLD = '1.0.0-42d3d75a-operit.9.2'
UPSTREAM = '1.0.0-42d3d75a56efe1a2e9902f52dc8006099c45d937'
NEW = '1.0.0-42d3d75a-operit.13'
OUT = ROOT / 'maven-release'
CLASSES = ROOT / 'build/intermediates/javac/debug/compileDebugJavaWithJavac/classes'
FAMILIES = (
    'io/flutter/embedding/engine/mutatorsstack/FlutterMutatorView',
    'io/flutter/plugin/platform/PlatformViewsController',
    'io/flutter/plugin/platform/PlatformViewsController2',
)

def cached(artifact, extension):
    """Find the exact cached artifact for the existing release coordinate."""
    if artifact in ('flutter_embedding_debug', 'flutter_embedding_profile'):
        return ROOT / 'upstream-maven' / artifact / f'{artifact}-{UPSTREAM}.{extension}'
    matches = list((CACHE / artifact / OLD).glob(f'*/{artifact}-{OLD}.{extension}'))
    if len(matches) != 1:
        raise ValueError(f'Expected one {artifact} {extension}: {matches}')
    return matches[0]

def is_family(name):
    """Identify the three modified classes and their nested classes."""
    return any(name == family + '.class' or name.startswith(family + '$') for family in FAMILIES)

def package(artifact):
    """Write a Maven coordinate and record original and output hashes."""
    destination = OUT / 'io/flutter' / artifact / NEW
    destination.mkdir(parents=True, exist_ok=True)
    source_jar = cached(artifact, 'jar')
    output_jar = destination / f'{artifact}-{NEW}.jar'
    with zipfile.ZipFile(source_jar) as source, zipfile.ZipFile(output_jar, 'w') as target:
        original = {item.filename: item for item in source.infolist()}
        replaced = []
        for item in source.infolist():
            if artifact.startswith('flutter_embedding_') and is_family(item.filename):
                replacement = CLASSES / item.filename
                if not replacement.is_file():
                    raise ValueError(f'Missing compiled class: {item.filename}')
                target.writestr(item, replacement.read_bytes())
                replaced.append(item.filename)
            else:
                target.writestr(item, source.read(item))
        if artifact.startswith('flutter_embedding_'):
            compiled = {p.relative_to(CLASSES).as_posix() for p in CLASSES.rglob('*.class')}
            if set(replaced) != compiled or any(f + '.class' not in replaced for f in FAMILIES):
                raise ValueError(f'Embedding class mismatch: {compiled}, {replaced}')
        elif replaced:
            raise ValueError('Native engine should remain unchanged')
    pom = cached(artifact, 'pom').read_text(encoding='utf-8')
    source_version = UPSTREAM if artifact in ('flutter_embedding_debug', 'flutter_embedding_profile') else OLD
    if pom.count(source_version) != 1:
        raise ValueError('Unexpected source POM version')
    (destination / f'{artifact}-{NEW}.pom').write_text(pom.replace(source_version, NEW), encoding='utf-8')
    with zipfile.ZipFile(source_jar) as old, zipfile.ZipFile(output_jar) as new:
        for name in original:
            if not (artifact.startswith('flutter_embedding_') and is_family(name)):
                if old.read(name) != new.read(name):
                    raise ValueError(f'Unexpected change: {name}')
        if set(old.namelist()) != set(new.namelist()):
            raise ValueError('JAR entry set changed')
    return {'artifact': artifact, 'source_sha256': hashlib.sha256(source_jar.read_bytes()).hexdigest(),
            'output_sha256': hashlib.sha256(output_jar.read_bytes()).hexdigest(), 'replaced': replaced}

if __name__ == '__main__':
    results = [package(a) for a in ('flutter_embedding_debug', 'flutter_embedding_profile',
                                    'flutter_embedding_release', 'arm64_v8a_release')]
    (OUT / 'provenance.json').write_text(json.dumps({'source_commit': 'dbcdcbbb37c78fb9861419ddbada2219c270b0e3',
            'base_coordinate': OLD, 'coordinate': NEW, 'artifacts': results}, indent=2), encoding='utf-8')
    (OUT / '.nojekyll').write_text('', encoding='utf-8')
    print(json.dumps(results, indent=2))
