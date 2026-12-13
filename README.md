# OS Forge

Give a teammate one place to start. Can they find the approved decision, open its source and tell you what still needs doing?

OS Forge builds a workspace from ordinary folders and Markdown files. You get a project map, editable procedures and a starting guide in your language. Keep the workspace under your control and use it with an assistant that can read and write there.

## See what a handoff looks like

[Try the interactive demo in Spanish](https://jtcorthorn.github.io/os-forge/)

The organizer moved a meeting to **16 May**. The room is still undecided. Your project page still links to the original brief for **14 May**. Both files open.

| What your teammate opens | Date they see | What they still need to do |
| --- | --- | --- |
| Original link | 14 May | Find the approved change before confirming the date |
| Corrected link | 16 May | Confirm the room |

Keep the old brief for history. Point the project page to the approved one. Now ask a teammate to start from that page and explain the next step without your help.

[Open the interactive example in Spanish on GitHub](references/relevo.html) and select **Download raw file**. Open the saved HTML file in a browser. It uses fictional examples and works offline. [Read the field guide in English](references/field-notes.md).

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

[Abre la muestra interactiva](references/relevo.html) descargando el archivo HTML y abriéndolo en tu navegador. El ejercicio incluye una práctica para tu asistente.

Si la organizadora cambió la fecha al 16, la ficha del 14 debe conservarse como antecedente. Enlaza la ficha aprobada y pide a un compañero que te diga qué falta confirmar. La prueba técnica opcional está al final.

> Usa OS Forge desde https://github.com/jtcorthorn/os-forge para ayudarme a construir mi propio OS. Muéstrame primero la estructura que propones y hazme las preguntas necesarias para adaptarla. Al terminar, déjame una guía breve para usar y mantener mi OS.

Abre una carpeta privada en un asistente con acceso a archivos. Dile qué áreas te sirven, qué carpetas ya funcionan, qué vas a compartir y cuál es tu primera tarea. Empieza con los archivos que necesitas para esa tarea. Tu guía enlaza el [catálogo de playbooks](assets/blueprint/00_System/Playbooks/MAPA.md) para elegir un procedimiento según el resultado que buscas.

## Optional check for developers

From the root of the [complete, unzipped repository](https://github.com/jtcorthorn/os-forge/archive/refs/heads/main.zip), run this with Python 3.10 or later. It uses temporary files and needs no account.

```sh
python scripts/check_handoff.py --demo
```

Both links pass the structural check. The first copy returns `different` and the corrected copy returns `match`. The script compares file hashes against a reference chosen in advance. It cannot decide which document was approved or verify that another person has access.

## Credits

OS Forge builds on Jake Van Clief’s [ICM Architect](https://github.com/RinDig/icm-architect) and the [Interpretable Context Methodology](https://arxiv.org/abs/2603.16021) by Jake Van Clief and David McDermott. It includes the [skill](assets/blueprint/00_System/Skills/icm-architect/SKILL.md) with its [MIT license](assets/blueprint/00_System/Skills/icm-architect/LICENSE). Forge adds a generator, editable playbooks, updates that protect local edits and checks you can run on the result.

## Verify the repository

```text
python -m unittest discover -s scripts -p "test_*.py"
```

For the full suite, install the optional extraction dependencies. Tests use synthetic data in temporary folders. [License and credits](THIRD_PARTY_NOTICES.md).
