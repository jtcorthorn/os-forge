# OS Forge

Build a personal operating system around your work. OS Forge adapts to the files, projects and routines you already have. Each new workspace includes a small set of playbooks for doing work and picking it up later.

Built on Jake Van Clief’s [ICM Architect](https://github.com/RinDig/icm-architect). OS Forge includes the [method](assets/blueprint/00_System/Skills/icm-architect/SKILL.md) and its [MIT license](assets/blueprint/00_System/Skills/icm-architect/LICENSE).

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

> Usa OS Forge desde https://github.com/jtcorthorn/os-forge para ayudarme a construir mi propio OS. Muéstrame primero la estructura que propones y hazme las preguntas necesarias para adaptarla. Al terminar, déjame una guía breve para usar y mantener mi OS.

Abre una carpeta privada en un asistente con acceso a archivos. Dile qué áreas te sirven, qué carpetas ya funcionan, qué vas a compartir y cuál es tu primera tarea. Empieza con los archivos que necesitas para esa tarea. Tu guía enlaza el [catálogo de playbooks](assets/blueprint/00_System/Playbooks/MAPA.md) para elegir un procedimiento según el resultado que buscas.

## Verify the repository

```text
python -m unittest discover -s scripts -p "test_*.py"
```

For the full suite, install the optional extraction dependencies. Tests use synthetic data in temporary folders. [License and credits](THIRD_PARTY_NOTICES.md).
