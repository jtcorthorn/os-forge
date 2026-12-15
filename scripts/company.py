"""Render owner-selected company areas. No discovery, permission changes or file moves."""
from pathlib import PureWindowsPath
from urllib.parse import quote
import re

RESERVED = {'00_system', '_meta', '_templates', '_inbox', '_agents', '_archive', '.git',
            'mapa.md', 'agents.md', 'claude.md', 'context.md', 'empieza_aqui.md'}
DEFAULTS = {'deliverables': 'Deliverables', 'drafts': 'Drafts',
            'decisions': 'Decisions.md', 'history': '_meta/BITACORA.md'}


def line(value, field):
    if not isinstance(value, str) or not value.strip() or re.search(r'[\x00-\x1f<>|\[\]`]', value):
        raise ValueError(f'{field} must be nonempty, plain, single-line text')
    return value.strip()


def folder(value, field, reserved=RESERVED):
    raw = line(value, field)
    parts = raw.split('/')
    if raw != value or parts[0].casefold() in reserved or any(
            not p or p != p.strip() or p.endswith('.') or re.search(r'[\\:*?"]', p)
            or p.casefold() in {'.git', '_archive'} or PureWindowsPath(p).is_reserved()
            for p in parts):
        raise ValueError(f'Invalid or reserved relative path for {field}: {raw}')
    return raw


def distinct(paths, value):
    for existing in paths:
        a, b = existing.casefold() + '/', value.casefold() + '/'
        if a.startswith(b) or b.startswith(a):
            raise ValueError(f'Overlapping routes: {value} and {existing}')
    paths.append(value)


def route_block(custom):
    if not isinstance(custom, dict) or set(custom) - DEFAULTS.keys():
        raise ValueError('Expected project routes for deliverables, drafts, decisions or history')
    routes = DEFAULTS | custom
    seen = []
    for key, value in routes.items():
        reserved = RESERVED - {'_meta'} if key in {'history', 'decisions'} else RESERVED
        distinct(seen, folder(value, key, reserved))
        if key in {'history', 'decisions'} and not value.lower().endswith('.md'):
            raise ValueError(f'{key} must be a Markdown file')
    return f"""## Where work goes

Use these routes relative to this project. Reuse the existing record for the same task.
- Final deliverables go in `{routes['deliverables']}/`. Link the current file and its evidence from the project map.
- Work in progress goes in `{routes['drafts']}/`. A newer draft never proves approval.
- Decisions and project lessons go in `{routes['decisions']}`. Record the date, owner, rationale, source, status and next action.
- Append verified changes once to `{routes['history']}`. Preserve the previous version before replacing a result.
- Only on request, save a continuation record in `_agents/checkpoints/` at the company root. Link to the actual deliverable.

Create missing project folders and its history on the first authorized output. The workspace root log covers setup only. Always use this project's history for project work, even when it does not exist yet. Consult the current map before writing, then reopen the result from that map. Resolve any conflicting convention with the owner before changing it."""


def guide(name, language):
    if language == 'es':
        return f"""# Espacio de trabajo de {name}

Abre la carpeta de la empresa con un asistente autorizado. Pídele que lea [AGENTS.md](AGENTS.md) y el [mapa](MAPA.md).
Consulta el [perfil de empresa](00_System/Identity/PROFILE.md), las [fuentes](00_System/Intake/MAPA.md) y los [permisos acordados](CONTEXT.md). Verifica el acceso real antes de trabajar.

1. Elige un encargo real y su [procedimiento](00_System/Playbooks/MAPA.md). Abre el mapa y el CONTEXT.md del proyecto.
2. Guarda el resultado en la ruta indicada. Actualiza su enlace en el mapa y la bitácora. Conserva la evidencia y los pendientes.
3. En otra sesión, pregunta «¿Qué aprobó el cliente y qué falta hacer?» sin dar la ruta del archivo. Comprueba la respuesta con el original. Si cambias de herramienta, repite la [prueba de acceso](00_System/Station/PRIMERA_SESION.md).

Los acuerdos y el historial viven en el proyecto. La [memoria](00_System/Memory/CONTEXT.md) recoge lecciones reutilizables. Un punto de continuación se crea solo si lo solicitas. La carpeta no guarda automáticamente los chats.

Consulta [métodos](00_System/Skills/MAPA.md), [responsabilidades](00_System/Skills/agent-fleet/SKILL.md) y [mantenimiento](00_System/Skills/os-maintenance/SKILL.md)."""
    return f"""# {name} company workspace

Open the company folder with an authorized assistant. Ask it to read [AGENTS.md](AGENTS.md) and the [map](MAPA.md).
Review the [company profile](00_System/Identity/PROFILE.md), [sources](00_System/Intake/MAPA.md) and [agreed boundaries](CONTEXT.md). Check actual access before starting.

1. Pick a real assignment and a [playbook](00_System/Playbooks/MAPA.md). Read the project's map and CONTEXT.md.
2. File the result at the agreed destination. Update the map link and history. Preserve the evidence and open actions.
3. In a fresh chat ask “What did the client approve and what is still open?” without supplying the file path. Verify against the original. Repeat the [access check](00_System/Station/PRIMERA_SESION.md) on a different host.

Decisions and history stay in the project. [Memory](00_System/Memory/CONTEXT.md) holds reusable lessons. Request a checkpoint when you need a handoff. Chats are never imported automatically.

See [methods](00_System/Skills/MAPA.md), [responsibilities](00_System/Skills/agent-fleet/SKILL.md) and [maintenance](00_System/Skills/os-maintenance/SKILL.md)."""


def render_company(result, config, language):
    areas = config.get('areas')
    if 'domains' in config or not isinstance(areas, list) or not areas:
        raise ValueError('A company requires an approved nonempty areas list instead of personal domains')
    owner = line(config['owner'], 'owner')
    def put(path, body):
        if path.endswith('MAPA.md') and len(body.splitlines()) > 60:
            raise ValueError(f'Map over 60 lines: {path}. Group related work in a shorter map.')
        result[path] = (body.strip() + '\n').encode('utf-8')

    put('EMPIEZA_AQUI.md', guide(owner, language))
    put('00_System/Identity/PROFILE.md', result['_templates/company/PROFILE.md'].decode() +
        f'\nWorkspace name: {owner}. Confirm the entity, human decision owners and actual access with them.\n')
    put('CONTEXT.md', result['_templates/company/CONTEXT.md'].decode() +
        '\nStart with [the company map](MAPA.md). Read the owning area and project contracts before writing. '
        'Each project defines its own filing routes. Keep the company independent from personal folders. '
        'Use the [profile](00_System/Identity/PROFILE.md) for authority and the [fleet registry](00_System/Agents/FLEET.md) for assigned roles.')
    put('AGENTS.md', f'# {owner} company entry\n\nRead [the company contract](CONTEXT.md). '
        'Use only authorized company records. Do not depend on a personal parent workspace.\n' +
        result['AGENTS.md'].decode().split('\n', 1)[1])
    root = [f'# {owner}', '', 'Start with the [guide](EMPIEZA_AQUI.md) and the [company contract](CONTEXT.md).',
            '', '| Need | Read |', '|---|---|', '| Choose a procedure | [Playbooks](00_System/Playbooks/MAPA.md) |',
            '| Sources, roles, memory and methods | [System](00_System/MAPA.md) |']
    paths = []
    for area in areas:
        if not isinstance(area, dict) or set(area) - {'path', 'purpose', 'label', 'owner', 'projects'}:
            raise ValueError('Expected a company area with path, label, purpose and optional owner and projects')
        path = folder(area.get('path'), 'area')
        distinct(paths, path)
        label = line(area.get('label', path.split('/')[-1]), 'area label')
        purpose = line(area.get('purpose'), 'purpose')
        lead = line(area.get('owner', 'Unconfirmed'), 'area owner')
        root.append(f'| {purpose} | [{label}]({quote(path)}/MAPA.md) |')
        put(path + '/CONTEXT.md', f"""# {label}

Purpose: {purpose}
Accountable owner: {lead}

Use only authorized company records. Check the current approval and source before drawing conclusions. Follow the project map and contract for each case. For work owned directly by this area, use the same defaults unless the owner has set other routes.

{route_block({})}""")
        links = [f'# {label}', '', purpose, '', 'Read [CONTEXT.md](CONTEXT.md).', '']
        projects = area.get('projects', [])
        if not isinstance(projects, list):
            raise ValueError('projects must be a list')
        project_paths = []
        for spec in projects:
            if not isinstance(spec, dict) or set(spec) - {'path', 'owner', 'outcome', 'routes'}:
                raise ValueError('Expected a project path and optional owner, outcome and routes')
            rel = folder(spec.get('path'), 'project')
            distinct(project_paths, rel)
            project = path + '/' + rel
            title = rel.split('/')[-1]
            lead_project = line(spec.get('owner', 'Unconfirmed'), 'project owner')
            outcome = line(spec.get('outcome', 'Confirm with the project owner'), 'outcome')
            links.append(f'- [{title}]({quote(rel)}/MAPA.md)')
            put(project + '/MAPA.md', f'# {title}\n\nRead [CONTEXT.md](CONTEXT.md). Link current records, sources and results here as they become available.')
            put(project + '/CONTEXT.md', f"""# {title}

Project owner: {lead_project}
Requested outcome: {outcome}

Check the governing sources, acceptance criteria and approvals before acting. Record any unknowns. Confirm the authorized writer and effective access. External actions need the accountable human's authorization.

{route_block(spec.get('routes', {}))}""")
        put(path + '/MAPA.md', '\n'.join(links))
    root += ['', 'Keep each original with its owner. Folder names do not grant access.']
    put('MAPA.md', '\n'.join(root))

