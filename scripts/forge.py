"""OS Forge: stdlib-only, preview-first, conflict-aware snapshot deployment."""
from __future__ import annotations
import argparse
import hashlib
import json
import re
import os
import tempfile
from company import render_company
from datetime import datetime
from pathlib import Path
from urllib.parse import unquote

FACTORY = Path(__file__).resolve().parents[1]
VERSION = '2.2.1'
STARTER_DOMAINS = ('10_Finances', '20_Ventures', '30_Projects', '40_Health',
                   '50_Learning', '60_Travel', '70_Records', '80_Library', '90_Archive')
DOMAIN_LINK = re.compile(r'\[([^\]]+)\]\((\d{2}_[A-Za-z]+)/MAPA\.md\)')

def blueprint_root():
    return FACTORY / 'assets' / 'blueprint'

def sha(data):
    return hashlib.sha256(data).hexdigest()

def canonical_path(path):
    # Some restricted Windows hosts return unresolved parent segments for new paths.
    # Resolve real symlinks first, then normalize any residual '..' before containment checks.
    resolved = path.resolve()
    if '..' in resolved.parts:
        resolved = Path(os.path.abspath(resolved)).resolve()
    if '..' in resolved.parts:
        raise ValueError(f'Could not establish the workspace path: {path}')
    return resolved


def contained(root, relative):
    candidate = canonical_path(root / relative)
    if not candidate.is_relative_to(canonical_path(root)):
        raise ValueError(f'Path escapes root: {relative}')
    return candidate

def read_json(path, fallback):
    return json.loads(path.read_text(encoding='utf-8-sig')) if path.exists() else fallback

def render_domain_routes(text, domains):
    lines = []
    for line in text.splitlines(keepends=True):
        link = DOMAIN_LINK.search(line)
        if link and link[2] in STARTER_DOMAINS:
            if link[2] not in domains:
                continue
            line = line[:link.start(1)] + domains[link[2]] + line[link.end(1):]
        lines.append(line)
    return ''.join(lines)

def render(config):
    blueprint = blueprint_root()
    if not (blueprint / 'MAPA.md').is_file():
        raise ValueError('Missing assets/blueprint/MAPA.md. Open the complete OS Forge package '
                         'with scripts and assets together before deploying.')
    mode = config.get('workspace_type', 'personal')
    if mode not in ('personal', 'company'):
        raise ValueError('workspace_type must be personal or company')
    if not isinstance(config.get('owner'), str) or not config['owner'].strip() or len(config['owner'].splitlines()) != 1:
        raise ValueError('A single-line owner name is required')
    if mode == 'personal' and 'areas' in config:
        raise ValueError('Company areas require workspace_type company')
    domains = {} if mode == 'company' else config.get('domains')
    if domains is not None:
        if not isinstance(domains, dict) or set(domains) - set(STARTER_DOMAINS):
            raise ValueError('domains must map starter domain folders to display names')
        if any(not isinstance(label, str) or not label.strip() or re.search(r'[\[\]|\\\r\n]', label)
               for label in domains.values()):
            raise ValueError('Each domain display name must fit on one Markdown table row')

    result = {}
    for path in sorted(blueprint.rglob('*')):
        if not path.is_file():
            continue
        # Workshop history and interpreter caches are not recipient templates.
        if any(part in {'_archive', '__pycache__', '.git'} for part in path.relative_to(blueprint).parts):
            continue
        if path.suffix.lower() in {'.pyc', '.pyo'}:
            continue
        relative = path.relative_to(blueprint).as_posix()
        area = path.relative_to(blueprint).parts[0]
        if domains is not None and area in STARTER_DOMAINS and area not in domains:
            continue
        data = path.read_bytes()
        if path.suffix.lower() in {'.md', '.txt', '.json', '.yaml', '.yml'}:
            text = data.decode('utf-8-sig').replace('{{OWNER}}', config['owner'])
            if '{{OWNER}}' in text:
                raise ValueError(f'Unresolved owner token: {relative}')
            if domains is not None and relative == 'MAPA.md':
                text = render_domain_routes(text, domains)
            elif domains is not None and area in domains and relative == f'{area}/MAPA.md':
                text = re.sub(r'^# [^\n]+', lambda _: f'# {domains[area]}', text, count=1)
            data = text.encode('utf-8')
        result[relative] = data
    entry_language = config.get('entry_language', 'en')
    if entry_language not in {'es', 'en'}:
        raise ValueError('entry_language supports es/en; translate other owner-facing languages locally')
    if entry_language == 'en' and ('EMPIEZA_AQUI.md' in result or 'entry_language' in config):
        entry = (FACTORY / 'assets' / 'entries' / 'en.md').read_text(encoding='utf-8-sig')
        result['EMPIEZA_AQUI.md'] = entry.replace('{{OWNER}}', config['owner']).encode('utf-8')
    if mode == 'company' and not config.get('_skills_update'):
        render_company(result, config, entry_language)
    for relative, extra in config.get('append', {}).items():
        contained(blueprint, relative)
        if relative not in result:
            raise ValueError(f'Append target absent from blueprint: {relative}')
        result[relative] += ('\n' + extra.strip() + '\n').encode('utf-8')
    # Intake is recipient-owned when supplied. A generic starter supports future recipients.
    if not config.get('external_intake', False):
        result['00_System/Intake/MAPA.md'] = b'# Intake\n\nNo sources have been supplied. Read CONTEXT.md, then use the owner profile to choose one useful first task.\n'
        result['00_System/Intake/CONTEXT.md'] = b'# Intake contract\n\nInputs: owner-supplied original files. Work: inventory relative paths, dates, formats and read failures; inspect task-relevant content. Outputs: generated source index and source-linked orientation. Human boundary: preserve originals and distinguish facts from inference. No cross-person data copies.\n'
        if mode == 'company':
            result['00_System/Intake/MAPA.md'] = b'# Company intake\n\nNo source inventory was supplied at installation. Record new sources in their owning area. Read [the contract](CONTEXT.md).\n'
    return result

def update_files(config):
    files = render(config)
    if not config.get('_skills_update'):
        return files
    return {k:v for k,v in files.items() if k.startswith('00_System/Skills/')}


def plan(config, target):
    expected = update_files(config)
    manifest = read_json(target / '_meta/forge-manifest.json', {'files': {}})
    old = manifest.get('files', {})
    scoped = config.get('_skills_update')
    if scoped:
        previous_hashes = read_json(FACTORY/'scripts/previous-skills.json', {})
        old = {k:v for k,v in old.items() if k in expected}
    rows = []
    # Detect case-fold collisions even when running on a case-sensitive host.
    folded = {}
    for rel in expected:
        key = rel.casefold()
        if key in folded:
            raise ValueError(f'Case collision: {folded[key]} and {rel}')
        folded[key] = rel
    for rel, data in expected.items():
        dest = contained(target, rel)
        if dest != target / rel:
            raise ValueError(f'Indirect destination needs an explicit local route: {rel}')
        if any(parent.exists() and not parent.is_dir() for parent in dest.parents if parent.is_relative_to(target)):
            raise ValueError(f'A file blocks the destination: {rel}')
        incoming = sha(data)
        if not dest.exists():
            state = 'add'
            current = None
        elif not dest.is_file():
            state, current = 'conflict', None
        else:
            current = sha(dest.read_bytes())
            baseline = old.get(rel, {}).get('sha256')
            if baseline is None:
                state = 'conflict'
            elif current == incoming:
                state = 'unchanged'
            elif incoming == baseline:
                state = 'kept-local'
            elif scoped and baseline != previous_hashes.get(rel):
                # A rendered append can be customized even when it matches the manifest.
                state = 'conflict'
            elif current == baseline:
                state = 'update'
            else:
                state = 'conflict'
        if scoped and state == 'add' and rel in old:
            state = 'kept-local'
        if (scoped and state == 'conflict' and rel in old and dest.is_file()
                and config.get('_keep_local')):
            state = 'kept-local'
        rows.append({'path': rel, 'action': state, 'current_sha256': current,
                     'incoming_sha256': incoming})
    for rel in sorted(set(old) - set(expected)):
        rows.append({'path': rel, 'action': 'retained-upstream-removal'})
    return expected, manifest, rows

def unique_archive(target):
    base = target / '_archive' / 'forge' / datetime.now().strftime('%Y-%m-%d')
    dest, n = base, 2
    while dest.exists():
        dest = base.with_name(base.name + f'_v{n}')
        n += 1
    return dest

JOURNAL = '_meta/forge-pending.json'
MANIFEST = '_meta/forge-manifest.json'


def atomic_write(path, data, before=None):
    """Complete a file beside its destination, then publish the verified bytes once."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, raw = tempfile.mkstemp(prefix='.forge-', suffix='.tmp', dir=path.parent)
    tmp = Path(raw)
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        if tmp.read_bytes() != data:
            raise IOError(f'Temporary file did not verify: {path}')
        if before is None:
            if os.name == 'nt':
                os.rename(tmp, path)  # On Windows an existing destination fails.
            else:
                os.link(tmp, path)  # Never replace a concurrently created file.
        else:
            if not path.is_file() or sha(path.read_bytes()) != before:
                raise RuntimeError(f'Concurrent modification: {path}')
            os.replace(tmp, path)
        if path.read_bytes() != data:
            raise IOError(f'Write verification failed: {path}')
    finally:
        tmp.unlink(missing_ok=True)


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def file_state(path):
    if path.is_file():
        return sha(path.read_bytes())
    return 'not-a-file' if path.exists() else None


def preserve(path, data):
    if not path.exists():
        atomic_write(path, data)
    if not path.is_file() or path.read_bytes() != data:
        raise RuntimeError(f'Backup differs from prior version: {path}')


def request_id(config, expected):
    payload = [VERSION, config, [(rel, sha(data)) for rel, data in sorted(expected.items())]]
    return sha(json.dumps(payload, sort_keys=True).encode())


def inspect_pending(target, expected, config, entry, manifest_hash):
    """Reconcile receipts with bytes, including a crash between rename and receipt."""
    if entry.get('request') != request_id(config, expected):
        raise ValueError('Incomplete deployment. Resume with the same package and configuration first.')
    if manifest_hash not in (entry['baseline'], sha(encoded(entry['manifest']))):
        raise ValueError('Manifest changed during an unfinished deployment. Review it before resuming.')
    if not re.fullmatch(r'_archive/forge/\d{4}-\d{2}-\d{2}(?:_v\d+)?', entry['archive']):
        raise ValueError('Invalid recovery archive')
    rows = entry['rows']
    if (len(rows) != len(expected) or {r['path'] for r in rows} != set(expected)
            or {k:v for k,v in entry['manifest']['files'].items() if k in expected} != {p:{'sha256':sha(data)} for p, data in expected.items()}):
        raise ValueError('Recovery plan differs from the requested workspace')
    conflicts = []
    todo = []
    for i, row in enumerate(rows):
        path = row['path']
        action = row['action']
        current = file_state(contained(target, path))
        prior = row['current_sha256']
        incoming = sha(expected[path])
        if action in ('unchanged', 'kept-local'):
            if current != prior:
                conflicts.append(path)
        elif action not in ('update', 'add') or (action == 'add') != (prior is None):
            raise ValueError('Invalid recovery action')
        elif current == incoming and i <= entry['next']:
            if action == 'update' and file_state(contained(target, entry['archive'] + '/' + path)) != prior:
                conflicts.append(path)
        elif current == prior and i >= entry['next']:
            todo.append((i, row))
        else:
            conflicts.append(path)
    return conflicts, todo


def deploy(config, target, apply=False):
    target = canonical_path(target)
    if target == FACTORY or target.is_relative_to(FACTORY) or FACTORY.is_relative_to(target):
        raise ValueError('Deployment must be outside the factory and its ancestor folders')
    pending = contained(target, JOURNAL)
    manifest_path = contained(target, MANIFEST)
    pending_hash = file_state(pending)
    baseline = file_state(manifest_path)
    resuming = pending_hash is not None
    if resuming:
        job = read_json(pending, {})
        expected = update_files(config)
        conflicts, todo = inspect_pending(target, expected, config, job, baseline)
        rows = job['rows']
    else:
        expected, previous, rows = plan(config, target)
        if 'version' in previous and previous.get('workspace_type', 'personal') != config.get('workspace_type', 'personal'):
            raise ValueError('Changing workspace type requires a separate root and reviewed migration.')
        conflicts = [r['path'] for r in rows if r['action'] == 'conflict']
        todo = [(i, r) for i, r in enumerate(rows) if r['action'] in {'add', 'update'}]
    counts = {action: sum(r['action'] == action for r in rows) for action in sorted({r['action'] for r in rows})}
    summary = {'target': str(target), 'version': VERSION, 'applied': False,
               'counts': counts, 'conflicts': conflicts, 'resuming': resuming, 'remaining': len(todo),
               'workspace_type': config.get('workspace_type', 'personal')}
    if config.get('_skills_update'):
        summary['changes'] = {r['path']:r['action'] for r in rows if r['action'] != 'unchanged'}
        summary['scope'] = 'skills only'
    if conflicts:
        summary['blocked'] = 'No files changed this attempt. Resolve local or unmanaged conflicts before applying.'
        return summary
    if not apply:
        return summary
    if not resuming:
        removals = [r['path'] for r in rows if r['action'] == 'retained-upstream-removal']
        if not todo and not removals and manifest_path.exists():
            summary.update(applied=True, no_op=True)
            return summary
        manifest = {'version': VERSION, 'owner': config['owner'], 'workspace_type': summary['workspace_type'],
                    'deployed_at': datetime.now().astimezone().isoformat(),
                    'files': {rel: {'sha256': sha(data)} for rel, data in expected.items()},
                    'retained_upstream_removals': sorted(set(previous.get('retained_upstream_removals', [])) | set(removals))}
        if config.get('_skills_update'):
            manifest = {**previous, 'skills_version':VERSION,
                        'skills_updated_at':manifest['deployed_at'],
                        'files':{**previous['files'], **manifest['files']}}
        active = [r for r in rows if r['path'] in expected]
        job = {'request': request_id(config, expected), 'baseline': baseline, 'manifest': manifest,
               'archive': unique_archive(target).relative_to(target).as_posix(),
               'rows': active, 'next': todo[0][0] if todo else len(active)}
        if baseline != file_state(manifest_path):
            raise RuntimeError('Manifest changed while preparing deployment')
        for row in active:
            if file_state(contained(target, row['path'])) != row['current_sha256']:
                raise RuntimeError(f'Concurrent modification: {row["path"]}')
        atomic_write(pending, encoded(job))
        pending_hash = sha(encoded(job))
    archive = contained(target, job['archive'])
    final = encoded(job['manifest'])
    if job['baseline'] is not None:
        backup = contained(archive, 'forge-manifest.json')
        if file_state(manifest_path) == job['baseline']:
            preserve(backup, manifest_path.read_bytes())
        if file_state(backup) != job['baseline']:
            raise RuntimeError('Previous manifest backup could not be verified')
    for n, (i, row) in enumerate(todo):
        rel = row['path']
        path = contained(target, rel)
        if row['action'] == 'update':
            original = path.read_bytes()
            if sha(original) != row['current_sha256']:
                raise RuntimeError(f'Concurrent modification: {rel}')
            preserve(contained(archive, rel), original)
        atomic_write(path, expected[rel], row['current_sha256'])
        job['next'] = todo[n+1][0] if n + 1 < len(todo) else len(job['rows'])
        receipt = encoded(job)
        atomic_write(pending, receipt, pending_hash)
        pending_hash = sha(receipt)
    conflicts, left = inspect_pending(target, expected, config, job, file_state(manifest_path))
    if conflicts or left:
        raise RuntimeError(f'Read-back failed before completion: {conflicts}')
    if file_state(manifest_path) != sha(final):
        atomic_write(manifest_path, final, job['baseline'])
    if file_state(pending) != pending_hash:
        raise RuntimeError('Progress changed before completion')
    pending.unlink()
    summary['archive'] = job['archive']
    summary.update(applied=True, verified_files=len(todo), remaining=0)
    return summary



def update(target, apply=False, keep_local=False):
    """Upgrade the shared library without rebuilding owner-specific areas."""
    target = canonical_path(target)
    for rel in (MANIFEST, JOURNAL, '_archive/forge'):
        if contained(target, rel) != target / rel:
            raise ValueError('Indirect control path. Review the workspace first.')
    prior = read_json(target / MANIFEST, {})
    files = prior.get('files', {})
    if not prior.get('version') or '00_System/Skills/MAPA.md' not in files or 'MAPA.md' not in files:
        raise ValueError('No supported Forge baseline. Preserve the OS and compare manually.')
    config = {'owner':prior['owner'], 'workspace_type':prior.get('workspace_type','personal'),
              '_skills_update':True, '_keep_local':keep_local}
    # Company rendering normally needs the original area configuration.
    # Skill templates are common across modes.
    return deploy(config, target, apply)


def verify(target):
    target = canonical_path(target)
    manifest = read_json(target / '_meta/forge-manifest.json', {'files': {}})
    incomplete = contained(target, JOURNAL).exists()
    missing, modified, broken, unresolved, long_maps, external = [], [], [], [], [], []
    # Only generated/current OS documentation, never text hidden in recipient original folders.
    company = manifest.get('workspace_type') == 'company'
    roots = [target / p for p in ('00_System', '_templates', '_inbox')]
    if not company:
        roots.extend(target / p for p in STARTER_DOMAINS)
    if company:
        # Only managed controls. Unrelated client records may be in nearby existing folders.
        managed = [contained(target, path) for path in manifest['files'] if path.endswith('.md')]
        docs = sorted(p for p in managed if p.is_file())
    else:
        docs = [p for p in target.glob('*.md')]
        docs += [p for root in roots if root.exists() for p in root.rglob('*.md')]
    for rel, item in manifest['files'].items():
        p = contained(target, rel)
        if not p.is_file(): missing.append(rel)
        elif sha(p.read_bytes()) != item['sha256']: modified.append(rel)
    for p in docs:
        # Retained snapshots keep their historical links; only active routes
        # determine navigation readiness. Managed-byte checks above still apply.
        if '_archive' in p.relative_to(target).parts:
            continue
        text = p.read_text(encoding='utf-8-sig')
        if '{{OWNER}}' in text: unresolved.append(p.relative_to(target).as_posix())
        if p.name == 'MAPA.md' and len(text.splitlines()) > 60:
            long_maps.append(p.relative_to(target).as_posix())
        for link in re.findall(r'\]\((<[^>]+>|[^)]+)\)',text):
            link = link.strip().strip('<>')
            if re.match(r'^[A-Za-z][A-Za-z0-9+.-]*:',link) or link.startswith('#'):
                continue
            link = unquote(link.split('#')[0])
            if not link: continue
            destination = canonical_path(p.parent / link)
            if not destination.is_relative_to(target):
                external.append({'file':p.relative_to(target).as_posix(),'link':link})
            if not destination.exists():
                broken.append({'file':p.relative_to(target).as_posix(),'link':link})
    has_map = 'MAPA.md' in manifest['files']
    return {'target':str(target),'managed_files':len(manifest['files']), 'markdown_checked':len(docs),
            'deployed_version':manifest.get('version'), 'skills_version':manifest.get('skills_version',manifest.get('version')), 'checker_version':VERSION,
            'root_map_managed':has_map, 'source_currency':'not verified',
            'missing_managed':missing,'locally_modified':modified,'broken_links':broken,
            'outside_root_links':external,'unresolved_tokens':unresolved,'maps_over_60_lines':long_maps,
            'runtime_adoption':'not verified','cloud_permissions':'not verified',
            'workspace_type':manifest.get('workspace_type','personal'), 'incomplete_deployment':incomplete,
            'pass':has_map and not (incomplete or missing or broken or unresolved or external or long_maps)}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command',required=True)
    d = sub.add_parser('deploy')
    d.add_argument('--config',type=Path,required=True)
    d.add_argument('--target',type=Path,required=True)
    d.add_argument('--apply',action='store_true')
    u = sub.add_parser('update', help='Preview or apply a skills-only upgrade')
    u.add_argument('--target', type=Path, required=True)
    u.add_argument('--apply', action='store_true')
    u.add_argument('--keep-local', action='store_true', help='Preserve all managed conflicts after review')
    v = sub.add_parser('verify')
    v.add_argument('--target',type=Path,required=True)
    args = parser.parse_args()
    try:
        if args.command == 'update':
            result = update(args.target, args.apply, args.keep_local)
        elif args.command == 'deploy':
            config = read_json(args.config,{})
            if '_skills_update' in config:
                raise ValueError('Use the update command for library updates')
            result = deploy(config,args.target,args.apply)
        else:
            result = verify(args.target)
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(result,ensure_ascii=False,indent=2))
    if result.get('conflicts') or result.get('pass') is False:
        raise SystemExit(2)

if __name__=='__main__': main()
