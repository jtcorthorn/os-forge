# OS Forge

**Build your own personal operating system with AI.**

OS Forge helps you turn your existing files, projects and knowledge into a personal workspace that you and your AI assistant can use, maintain and build on over time. Everything lives in ordinary folders and Markdown files, under your control.

OS Forge is a skill you give to an AI assistant with file access. You install the skill once and build your own workspace in a separate folder. You can open that folder in any text editor, or pick up your work with another assistant that can read it.

[Explore a sample workspace](https://jtcorthorn.github.io/os-forge/) or open [references/os-forge.html](references/os-forge.html) in a browser after unzipping the download to take the tour offline.

## Build · Think · Learn

Build your workspace with OS Forge or use one skill on its own. Both work with an assistant that can read Markdown. No account connection or Python is needed for either standalone skill.

| Try it | What changes | Download |
| --- | --- | --- |
| [Think with Supercriterio](https://jtcorthorn.github.io/os-forge/supercriterio/) | Change one fee and see when the better quote changes. | [Supercriterio ZIP](https://github.com/jtcorthorn/os-forge/releases/download/v1.2.0/supercriterio.zip) · [Source](assets/blueprint/00_System/Skills/supercriterio/SKILL.md) |
| [Learn with OS Integrate](https://jtcorthorn.github.io/os-forge/os-integrate/) | Turn a session into a decision, an owner and an open action. | [OS Integrate ZIP](https://github.com/jtcorthorn/os-forge/releases/download/v1.2.0/os-integrate.zip) · [Source](assets/blueprint/00_System/Skills/os-integrate/SKILL.md) |

Unzip one folder and point your assistant at its `SKILL.md`. Try “Use Supercriterio” before a choice and “Close and integrate” when you finish. Both default to English. The workspace guide also defaults to English. For existing configurations that relied on Spanish, set `"entry_language": "es"` before upgrading.

### Español

[Recorre OS Forge en español](https://jtcorthorn.github.io/os-forge/?lang=es). Descarga una de las carpetas de arriba, descomprímela y pide a tu asistente que lea su `SKILL.md`. Prueba [«Aplica supercriterio»](https://jtcorthorn.github.io/os-forge/supercriterio/?lang=es) para decidir o [«Reflexiona e integra»](https://jtcorthorn.github.io/os-forge/os-integrate/?lang=es) para cerrar. Para generar la guía de inicio en español, elige `"entry_language": "es"`.

## What you get

- **A workspace that fits your life.** Choose areas such as Projects, Travel or Library. A [map](assets/blueprint/MAPA.md) connects them, and a short [start guide](assets/entries/en.md) explains how to use your setup.
- **Memory you can inspect.** Save decisions, open questions and next steps as notes. Link each important claim back to the document and passage it came from. The included tools can inventory files, extract text, search it and check that your originals are intact.
- **[Five editable playbooks](assets/blueprint/00_System/Playbooks/MAPA.md).** Organize new material, answer a question with sources, make a decision, resume work and maintain the workspace. [Add your own](assets/blueprint/_templates/playbook/PLAYBOOK.md) for the work you repeat.
- **A [library of skills](assets/blueprint/00_System/Skills/MAPA.md).** Bring in methods for research, writing, spreadsheets, presentations and more as you need them.
- **An assistant that knows where to start.** Begin with one assistant. The [Agent Fleet guide](assets/blueprint/00_System/Skills/agent-fleet/SKILL.md) helps you define specialist roles if a responsibility needs its own context. Running separate agents depends on the tools and permissions you provide.

## How it works

1. **Choose a first task.** Tell your assistant what you want to accomplish, which files matter, which folders already work and what should stay private.
2. **Review the structure.** Your assistant proposes the areas and shows where things will go. Keep, rename or drop areas before it builds. Your originals stay in place unless you explicitly ask to move them.
3. **Use it on real work.** Your assistant creates the workspace, helps complete the first task and saves the result with its sources. It leaves a guide called `EMPIEZA_AQUI.md` in your language.

For example, give your assistant two quotes for a studio move. Ask what each price includes and which costs are still open. A useful result is a comparison linked to both quotes, with the remaining question saved under Projects. In a new session you can ask, “What do I still need to find out before I book the move?”

## Getting started

You need an AI assistant that can read the complete skill and write to a folder you choose, plus **Python 3.10 or later** for the scripts. The core tools use the Python standard library. PDF and spreadsheet extraction may need [optional packages](references/runtime.md). You can start without connecting any accounts.

1. [Download the complete ZIP](https://github.com/jtcorthorn/os-forge/archive/refs/heads/main.zip) and unzip it, or clone the repository. Keep `SKILL.md`, `scripts/`, `references/` and `assets/` together.
2. **In Codex**, name the complete folder `os-forge` and place it under `~/.agents/skills/` for your user or `.agents/skills/` for one project. **With another assistant**, point it at [SKILL.md](SKILL.md) in the unzipped folder. Make sure it can read the supporting files.
3. Open a separate private folder for your workspace. Give your assistant access only to the files you want to use. Paste this request.

```text
Use OS Forge to build my personal OS. Ask what I want to work on first, which folders I already use and what should stay private. Show me the structure before you build it. Keep my originals in place. Help me finish one real task, save the result with links to its sources and leave me a short guide to using and maintaining my OS.
```

If your assistant can only chat, it can propose a structure. To create and verify the workspace, use an assistant with file access. For a manual setup, see the [build guide](references/build.md).

## What happens next

| When you want to… | Try asking your assistant… |
| --- | --- |
| Bring in a document | “Read this new quote, link it to the project and show me what changed.” |
| Pick up a project in a fresh chat | “Read my workspace map, find the studio move and show me the last decision and open questions.” |
| Check your setup | “Use the maintenance playbook to check that the map leads to my work and that the source links still open.” |

You can edit the Markdown yourself. When updating an existing workspace, preview changes first. The generator preserves local edits and flags conflicts for review. See [maintenance](assets/blueprint/00_System/Skills/os-maintenance/SKILL.md) and [how to organize originals](references/organization.md).

## Credits and verification

OS Forge builds on Jake Van Clief’s [ICM Architect](https://github.com/RinDig/icm-architect) and the [Interpretable Context Methodology](https://arxiv.org/abs/2603.16021) by Jake Van Clief and David McDermott. The [bundled skill](assets/blueprint/00_System/Skills/icm-architect/SKILL.md) includes its [MIT license](assets/blueprint/00_System/Skills/icm-architect/LICENSE). See [license and credits](THIRD_PARTY_NOTICES.md).

Developers can install the optional extraction dependencies and run the test suite from the repository root. Tests use synthetic data in temporary folders.

```sh
python -m unittest discover -s scripts -p "test_*.py"
```
