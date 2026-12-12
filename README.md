# OS Forge

Pick up a project in a fresh chat. Find the decision that still applies, open its source and see what needs doing next. OS Forge builds a personal workspace in ordinary folders and Markdown files, alongside the work you already have.

OS Forge builds on Jake Van Clief’s [ICM Architect](https://github.com/RinDig/icm-architect) and the [Interpretable Context Methodology](https://arxiv.org/abs/2603.16021) by Jake Van Clief and David McDermott. It includes the [skill](assets/blueprint/00_System/Skills/icm-architect/SKILL.md) with its [MIT license](assets/blueprint/00_System/Skills/icm-architect/LICENSE). Forge adds a generator, editable playbooks, updates that protect local edits and checks you can run on the result.

## Try a meeting that moved

The meeting moved from 14 May to 16 May. Both briefs still open. Which one will the next person find? From a [complete copy of this repository](https://github.com/jtcorthorn/os-forge/archive/refs/heads/main.zip), run this with Python 3.10 or later. The example uses temporary files and needs no account.

```text
python scripts/check_handoff.py --demo
```

Both maps pass the link check. The old brief gives `different`. After the map is corrected, the receiver's copy gives `match`. [Try it on your own work and measure the result](references/field-notes.md).

## Start here

Give your assistant the link to this repo and copy this request:

> Use OS Forge from https://github.com/jtcorthorn/os-forge to help me build my own OS. Show me the structure you propose and ask the questions needed to adapt it. At the end, leave me a short guide to using and maintaining my OS.

The assistant starts by proposing areas such as projects, businesses, travel and a library. Tell it what to keep, add or rename, what already works, who can access each area and the first task you want to do. Your OS lives in a separate folder under your control.

Use an assistant that can read the full repo and write to your chosen folder. If your assistant cannot read the repository from the link, clone it and point the assistant at its [SKILL.md](SKILL.md). For Codex skill discovery, place the complete folder under `~/.agents/skills/os-forge` or a project’s `.agents/skills/os-forge`. The core scripts use Python 3.10+. [Runtime requirements](references/runtime.md)

## What you get

- A map of your own areas and an `EMPIEZA_AQUI.md` guide in your language.
- [Five starter playbooks](assets/blueprint/00_System/Playbooks/MAPA.md) to organize material, answer a question with sources, make a decision, resume work and maintain the OS. Use the [template](assets/blueprint/_templates/playbook/PLAYBOOK.md) to add a procedure you use regularly.
- Source-linked knowledge and a route for bringing in new material. Originals stay where they are unless you ask Forge to reorganize them.
- The [maintenance playbook](assets/blueprint/00_System/Skills/os-maintenance/SKILL.md) to check routes, handoffs and recovery.
- The [Agent Fleet playbook](assets/blueprint/00_System/Skills/agent-fleet/SKILL.md) to use a general assistant and add dedicated roles when the work calls for them.

## Guía breve en español

La reunión cambió del 14 al 16 de mayo. Las dos fichas siguen disponibles. [Descarga el repositorio](https://github.com/jtcorthorn/os-forge/archive/refs/heads/main.zip), descomprímelo y ejecuta `python scripts/check_handoff.py --demo` desde esa carpeta. Verás qué fecha encuentra quien retoma el trabajo antes y después de corregir el mapa. El ejemplo usa archivos ficticios.

> Usa OS Forge desde https://github.com/jtcorthorn/os-forge para ayudarme a construir mi propio OS. Muéstrame primero la estructura que propones y hazme las preguntas necesarias para adaptarla. Al terminar, déjame una guía breve para usar y mantener mi OS.

Abre una carpeta privada en un asistente con acceso a archivos. Dile qué áreas te sirven, qué carpetas ya funcionan, qué vas a compartir y cuál es tu primera tarea. Empieza con los archivos que necesitas para esa tarea. Tu guía enlaza el [catálogo de playbooks](assets/blueprint/00_System/Playbooks/MAPA.md) para elegir un procedimiento según el resultado que buscas.

## Verify the repository

```text
python -m unittest discover -s scripts -p "test_*.py"
```

For the full suite, install the optional extraction dependencies. Tests use synthetic data in temporary folders. [License and credits](THIRD_PARTY_NOTICES.md).
