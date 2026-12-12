"""Compare a reviewed file with the copy found by the receiver. Read-only outside the demo."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import tempfile


def digest(stream):
    result = hashlib.sha256()
    for block in iter(lambda: stream.read(1024 * 1024), b''):
        result.update(block)
    return result.hexdigest()


def compare(approved: Path, received: Path) -> dict:
    """A missing file, a read failure or two names for one file leave delivery unverified."""
    try:
        if not approved.is_file() or not received.is_file():
            return {'status': 'incomplete', 'reason': 'missing or unreadable file'}
        with approved.open('rb') as source, received.open('rb') as copy:
            before = [os.fstat(f.fileno()) for f in (source, copy)]
            if os.path.samestat(*before):
                return {'status': 'incomplete', 'reason': 'same file on both sides'}
            left, right = digest(source), digest(copy)
            for prior, path in zip(before, (approved, received)):
                after = path.stat()
                if (not os.path.samestat(prior, after) or prior.st_size != after.st_size
                        or prior.st_mtime_ns != after.st_mtime_ns):
                    return {'status': 'incomplete', 'reason': 'file changed during comparison'}
    except OSError as error:
        return {'status': 'incomplete', 'reason': type(error).__name__}
    return {'status': 'match' if left == right else 'different',
            'approved_sha256': left, 'received_sha256': right}


def demo():
    """Reproduce a stale but valid map link in a temporary, generated workspace."""
    import forge

    with tempfile.TemporaryDirectory(prefix='forge-handoff-') as folder:
        root = Path(folder).resolve() / 'workspace'
        config = {'owner': 'Example', 'entry_language': 'en', 'domains': {'30_Projects': 'Projects'}}
        built = forge.deploy(config, root, apply=True)
        if not built['applied']:
            raise RuntimeError('Demo workspace could not be created')
        project = root / '30_Projects'
        index = project / 'MAPA.md'
        original = index.read_text(encoding='utf-8')
        approved = root / 'approved.md'
        approved.write_bytes(b'Meeting on 16 May. Room pending.\n')
        (project / 'first.md').write_bytes(b'Meeting on 14 May. Room pending.\n')
        shutil.copyfile(approved, project / 'corrected.md')
        results = []
        for filename in ('first.md', 'corrected.md'):
            index.write_text(original + f'\n[Meeting brief]({filename})\n', encoding='utf-8')
            # The synthetic fixture uses one simple link. Real users follow their own map.
            links = re.findall(r'^\[Meeting brief\]\(([^)]+)\)$', index.read_text(encoding='utf-8'), re.M)
            if len(links) != 1:
                raise RuntimeError('Expected a single meeting brief')
            found = project / links[0]
            results.append({'found': found.read_text(encoding='utf-8').strip(),
                            'structure_passed': forge.verify(root)['pass'],
                            'handoff': compare(approved, found)['status']})
        passed = (all(row['structure_passed'] for row in results)
                  and [row['handoff'] for row in results] == ['different', 'match'])
        return {'approved': approved.read_text(encoding='utf-8').strip(),
                'before': results[0], 'after': results[1], 'pass': passed}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--demo', action='store_true', help='Run a fictional meeting in a temporary OS')
    parser.add_argument('--approved', type=Path, help='Independently reviewed original')
    parser.add_argument('--received', type=Path, help='Separate file found at the destination')
    args = parser.parse_args()
    if args.demo:
        if args.approved or args.received:
            parser.error('Use --demo alone')
        result = demo()
        code = 0 if result['pass'] else 1
    else:
        if not (args.approved and args.received):
            parser.error('Provide both --approved and --received, or use --demo')
        result = compare(args.approved, args.received)
        code = {'match': 0, 'different': 1, 'incomplete': 2}[result['status']]
    print(json.dumps(result, indent=2))
    return code


if __name__ == '__main__':
    raise SystemExit(main())
