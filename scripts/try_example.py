#!/usr/bin/env python3
"""Build the fictional River Pavilion case in a new directory only."""
from pathlib import Path
import argparse
import json
from urllib.parse import quote

import forge

CASE = '30_Projects/River Pavilion'
SOURCES = {
    'Brief/Approval.md': """# Client design review · 12 May

Item 4. “We approve façade V2 for the River Pavilion presentation. Please send any changes back for approval.”
""",
    'Brief/Presentation.md': """# Friday presentation

Mia, the lead architect, owns the review. The studio prefers the folded roof if approved.
A new revision needs written client approval by Thursday at 12:00, inclusive, to be presented Friday.
The earlier approved version remains available. Mia will check the client's reply at noon.
""",
    'Design/MAPA.md': """# Façade options

Check the [client record](../Brief/Approval.md) and [deadline](../Brief/Presentation.md).
Compare [V2](Facade-V2.md) and [V3](../Drafts/Facade-V3.md). Keep their approval status separate.
""",
    'Design/Facade-V2.md': """# River Pavilion · V2

11 May. Level roof. See [the client's decision](../Brief/Approval.md).
""",
    'Drafts/Facade-V3.md': """# River Pavilion · V3

14 May. Folded roof. Internal proposal pending client review.
""",
    'Budget/Review.md': """# Design allowance

The approved package covers V2. The V3 estimate still needs review.
"""
}

SAVED = {
    'Deliverables/Facade-review.md': """# River Pavilion · Façade review

Use V2 for Friday. [Item 4](../Brief/Approval.md) identifies V2. The [later V3](../Drafts/Facade-V3.md) remains a draft.
Mia will [check for written V3 approval by Thursday at noon](../Brief/Presentation.md). Nothing has been sent.
""",
    'Decisions.md': """# Design review · 15 May

Mia selected V2 as the working plan for Friday. [Client approval](Brief/Approval.md) covers V2.
Revisit only if written V3 approval arrives by [Thursday at noon](Brief/Presentation.md).
Mia owns the check. [Review](Deliverables/Facade-review.md).
""",
    '_meta/BITACORA.md': """# Project history

- 12 May. Client [approved V2](../Brief/Approval.md).
- 14 May. Team prepared [draft V3](../Drafts/Facade-V3.md).
- 15 May. Mia filed the [review](../Deliverables/Facade-review.md). See [decision and open action](../Decisions.md).
"""
}


def create(target, start_only=False, language='en'):
    target = forge.canonical_path(target)
    if target.exists() or target.is_relative_to(forge.FACTORY) or forge.FACTORY.is_relative_to(target):
        raise ValueError('Choose a new demo directory outside the package. Existing folders remain untouched.')
    config = forge.read_json(forge.FACTORY / 'references/forma.example.json', {})
    config['entry_language'] = language
    target.mkdir(parents=True)
    folder = target / CASE
    data = dict(SOURCES)
    if not start_only:
        data.update(SAVED)
    for rel, text in data.items():
        forge.atomic_write(folder / rel, text.encode('utf-8'))
    forge.atomic_write(target / '00_System/Intake/instance.json', forge.encoded(config))
    status = forge.deploy(config, target, apply=True)
    if not status['applied']:
        raise RuntimeError(status)
    # These are owner records added after installation, not new defaults.
    def append(rel, text):
        path = target / rel
        previous = path.read_bytes()
        forge.atomic_write(path, previous + text.encode('utf-8'), forge.sha(previous))
    record_links = ''.join(f'- [{name}]({quote(name)})\n' for name in data)
    append(CASE + '/MAPA.md', '\n## Fictional case records\n\n' + record_links)
    append('00_System/Intake/MAPA.md', f'\nDemo added after setup. [Design records](../../{quote(CASE)}/MAPA.md). All records are fictional.\n')
    if not start_only:
        forge.atomic_write(target / '00_System/Memory/Review.md', (
            '# Reviewing a revision · 15 May\n\nRecord the exact approved revision and approval time. '
            'If the revision is unclear, ask before issuing. [Evidence](../../30_Projects/River%20Pavilion/Decisions.md).\n').encode())
        append('00_System/Memory/CONTEXT.md', '\n[Reviewing a revision](Review.md)\n')
        forge.atomic_write(target / '_agents/checkpoints/Review.md', (
            '# Requested handoff · 15 May\n\nActive. Mia owns the written approval check by Thursday noon. '
            'Read the [review](../../30_Projects/River%20Pavilion/Deliverables/Facade-review.md) '
            'and verify the client record before changing the plan. No external actions authorized.\n').encode())
        append(CASE + '/MAPA.md', '- [Requested handoff](../../_agents/checkpoints/Review.md)\n')
    checked = forge.verify(target)
    if not checked['pass']:
        raise RuntimeError(checked)
    return {'workspace': str(target), 'fictional': True, 'saved_review': not start_only, 'verified': True}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--target', required=True, type=Path)
    parser.add_argument('--start-only', action='store_true', help='Supply the brief and designs without the answer.')
    parser.add_argument('--lang', choices=('en','es'), default='en')
    args = parser.parse_args()
    try:
        print(json.dumps(create(args.target, args.start_only, args.lang)))
    except ValueError as error:
        parser.error(str(error))
