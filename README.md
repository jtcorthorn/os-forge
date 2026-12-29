# OS Forge

**v2.2.1** includes Yokoten and Ultimate Maintenance. [Update an existing OS safely / Actualizar un OS existente](references/update.md). Run the update command from the extracted package with Python 3.10+.

**Your files. Your structure. Any AI.**

OS Forge is a skill that helps a person or a company organize work in ordinary folders. It adds small Markdown maps and instructions so an assistant with file access can find the right source, save the result in the agreed place and pick up in a new session.

[Explore the company example](https://jtcorthorn.github.io/os-forge/?mode=company#workspace) · [Explore a personal OS](https://jtcorthorn.github.io/os-forge/?mode=personal#workspace) · [Español](#español) · [Download the complete ZIP](https://github.com/jtcorthorn/os-forge/releases/latest/download/os-forge.zip)

## Browse procedures with Playbook Atlas

[Download the single HTML file](https://raw.githubusercontent.com/jtcorthorn/os-forge/main/references/playbook-atlas.html) with Save As, then open it locally in a modern browser. Search for `receipt` and open **Close the month**. The four examples are fictional.

Choose **Open Markdown files** to replace the examples with your own procedures. Try the five method files under `assets/blueprint/00_System/Playbooks/`. Start each file with `# Title`, optionally add a separate `System: Finance` line, then add steps under `##` headings. Files without a system appear under General. Markdown is shown as text. Files stay in the current tab. Reselect after changes. No server, login or installation required.

## Follow a question through the folders

> What was the last façade design approved by the client, and what do we still need to do?

The fictional team at Forma Studio is preparing Friday’s presentation. Someone has drafted V3. The client approved V2. Open [the guided tour](https://jtcorthorn.github.io/os-forge/?mode=company#workspace) and select **View Markdown** to see how the assistant finds the answer.

```text
Forma Studio/
├── AGENTS.md                      Shared starting instructions
├── CLAUDE.md                      Points to AGENTS.md
├── MAPA.md                        Routes questions to the right area
├── 00_System/                     Methods, roles and reusable lessons
└── 30_Projects/
    ├── MAPA.md
    └── River Pavilion/
        ├── MAPA.md                Sources and current work
        ├── CONTEXT.md             Owners, approvals and filing rules
        ├── Brief/Approval.md      Client confirmation for V2
        ├── Design/Facade-V2.md
        ├── Drafts/Facade-V3.md
        ├── Deliverables/Facade-review.md
        ├── Decisions.md
        └── _meta/BITACORA.md      Dated history
```

A second assistant can reopen the review, check the client’s words and find Mia’s next action. It needs permission to read the same files. OS Forge leaves chats in their original application. Your assistant and storage provider handle execution, synchronization and access.

**Try it on disk.** With Python 3.10 or later, run the following from the unzipped package, then open the new folder in a fresh session.

```sh
python scripts/try_example.py --target ../Forma-Demo
python scripts/forge.py verify --target ../Forma-Demo
```

Ask the question above without giving the file path. Expect V2, a pending V3 and Mia’s check for written approval by Thursday at noon. The example refuses existing directories. To do the exercise without a saved answer, use [the company guide](references/company.md). For an offline tour open [references/os-forge.html](references/os-forge.html).

## Build · Think · Learn

| Skill | Try it | Download |
| --- | --- | --- |
| [OS Forge](SKILL.md) | [Browse the folders](https://jtcorthorn.github.io/os-forge/#workspace) and follow the decision back to its source. | [Complete ZIP](https://github.com/jtcorthorn/os-forge/releases/latest/download/os-forge.zip) |
| [Supercriterio](assets/blueprint/00_System/Skills/supercriterio/SKILL.md) | [Change the approval time](https://jtcorthorn.github.io/os-forge/supercriterio/) to see which façade to present. | [Standalone ZIP](https://github.com/jtcorthorn/os-forge/releases/latest/download/supercriterio.zip) |
| [OS Integrate](assets/blueprint/00_System/Skills/os-integrate/SKILL.md) | [Record what changed](https://jtcorthorn.github.io/os-forge/os-integrate/), who owns the next step and what to reuse. | [Standalone ZIP](https://github.com/jtcorthorn/os-forge/releases/latest/download/os-integrate.zip) |
| [Yokoten](assets/blueprint/00_System/Skills/yokoten/SKILL.md) | [Find a second use](https://jtcorthorn.github.io/yokoten/) | [Kit](https://github.com/jtcorthorn/yokoten/archive/refs/tags/v1.0.1.zip) |
| [Ultimate Maintenance](assets/blueprint/00_System/Skills/os-maintenance/SKILL.md) | [Check a delivery](references/maintenance.html) | [Standalone ZIP](https://github.com/jtcorthorn/os-forge/releases/download/v2.2.1/os-maintenance.zip) |

Supercriterio and OS Integrate work with a Markdown-reading assistant. Unzip one folder, point the assistant at its `SKILL.md`, then ask “Use Supercriterio” or “Close and integrate” (“Integra OS” in Spanish). OS Integrate checks the current work, the procedure, opportunities for reuse and lessons for next time. Neither requires Python or the full workspace.

## Getting started

1. [Download OS Forge](https://github.com/jtcorthorn/os-forge/releases/latest/download/os-forge.zip) and unzip it. Keep `SKILL.md`, `scripts/`, `references/` and `assets/` together. The scripts use Python 3.10 or newer. For PDF and spreadsheet extraction, see [optional dependencies](references/runtime.md).
2. Give your assistant access to this skill and a separate authorized workspace. In Codex, put the complete `os-forge` folder in `~/.agents/skills/` or the project’s `.agents/skills/`. With another assistant, ask it to read [SKILL.md](SKILL.md) and its supporting files. A chat-only app can suggest a structure. Creating and verifying it requires file access.
3. Choose a starting request and paste it into your assistant.

### Personal OS

> Use OS Forge to build my personal OS. Ask which folders I already use, what should stay private and what I want to finish first. Show me the structure before writing. Keep originals in place, complete one task and show me how to find the result again.

Choose areas such as Finances, Ventures, Projects and Travel. Start with the areas that matter. See the [personal configuration](assets/instance.example.json).

### Company OS

> Use OS Forge to build a company OS. Find out how we work, who owns each area, which folders we already use and what must be restricted. Propose a structure and show me where drafts, deliverables, decisions and history will go before writing. Preserve originals. Complete one approved task and test it from a new session.

Adapt [the company configuration](references/forma.example.json) to the actual team. The [company guide](references/company.md) covers custom paths, access boundaries and existing files. The example studio is optional. Each company uses its own root.

## Where does knowledge live?

- **Navigation.** `MAPA.md` tells the assistant where to look. `CONTEXT.md` describes the work and its rules. The short [entry guide](assets/entries/en.md) is delivered as `EMPIEZA_AQUI.md`.
- **Past work.** Project maps link to current results and evidence. Project histories record dated changes. Decisions stay with their owner. [Memory](assets/blueprint/00_System/Memory/CONTEXT.md) holds reusable, source-linked lessons. An explicitly requested [checkpoint](assets/blueprint/00_System/Checkpoints/CONTEXT.md) records how to resume and links to the deliverable.
- **Methods.** Choose from [five editable playbooks](assets/blueprint/00_System/Playbooks/MAPA.md), add [skills](assets/blueprint/00_System/Skills/MAPA.md) or define [specialist roles](assets/blueprint/00_System/Skills/agent-fleet/SKILL.md) when a responsibility calls for one. No agents, accounts or schedules are activated automatically.

## Updates and search

[Preview each update](references/build.md) before applying it. Local edits survive unchanged upstream releases. Conflicts block the affected deployment. If interrupted, use the same package, configuration and target to resume. Check `incomplete_deployment` and `pass` with `verify` before relying on the result.

[Local search](references/extraction.md) shows distinct paths for identical content and spreads findings across documents. Use the approval record to determine which version governs. Search in a host application follows that app’s own rules.

Existing personal configurations remain personal. English is the default. Set `"entry_language": "es"` for Spanish, including older workspaces that relied on an implicit Spanish default. See [maintenance](assets/blueprint/00_System/Skills/os-maintenance/SKILL.md) and [organizing originals](references/organization.md).

## Español

[Explora la empresa](https://jtcorthorn.github.io/os-forge/?mode=company&lang=es#workspace) · [Explora el OS personal](https://jtcorthorn.github.io/os-forge/?mode=personal&lang=es#workspace) · [Decide con Supercriterio](https://jtcorthorn.github.io/os-forge/supercriterio/?lang=es) · [Aprende con OS Integrate](https://jtcorthorn.github.io/os-forge/os-integrate/?lang=es)

Descarga el ZIP, descomprímelo y pide al asistente que lea `SKILL.md`. Elige «OS personal» u «OS de empresa» y selecciona español. Para una empresa, empieza por el trabajo real, las carpetas existentes, los responsables y los límites de acceso. Prueba [el caso ficticio](references/company.md#español) sin utilizar información de tu equipo.

> Usa OS Forge para organizar mi espacio. Antes de escribir, muéstrame la estructura y dónde se guardarán las decisiones, los borradores y las entregas. Respeta los originales. Completa una tarea autorizada y comprueba que se puede retomar desde otra sesión.

## Credits and verification

OS Forge builds on Jake Van Clief’s [ICM Architect](https://github.com/RinDig/icm-architect) and the [Interpretable Context Methodology](https://arxiv.org/abs/2603.16021) by Jake Van Clief and David McDermott. The [bundled skill](assets/blueprint/00_System/Skills/icm-architect/SKILL.md) includes its [MIT license](assets/blueprint/00_System/Skills/icm-architect/LICENSE). See [license and credits](THIRD_PARTY_NOTICES.md).

Developers can install the optional extraction dependencies and run the test suite from the repository root. Tests use synthetic data in temporary folders.

```sh
python -m unittest discover -s scripts -p "test_*.py"
```
