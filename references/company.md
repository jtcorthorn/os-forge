# Build a company workspace

Use a separate root controlled by the company. Give the assistant only the access the task needs. A company setup creates its own entry, area maps, project instructions and shared procedures. It requires no personal workspace.

## Start with the work

Ask one team to show a real task from intake to delivery. Identify who owns each result, who can approve it, where people already look for it, and which files are restricted. Reuse their working folders and vocabulary. Map the proposed destinations back to one real example before writing.

Keep restricted areas on appropriately controlled storage. A folder name or a Markdown instruction cannot enforce access. Do not put sensitive information or links in a team map if the team should not see them. Check access separately for each intended reader.

Give your assistant this request.

> Use OS Forge to build a company workspace. Learn our existing structure, recurring work, owners and privacy boundaries. Propose a map, the exact destinations for the first project and how to record decisions before writing. Preserve originals. Complete one approved task, then test whether a fresh session can find it without a path hint.

## Try Forma Studio

[Play the folder tour](https://jtcorthorn.github.io/os-forge/?mode=company#workspace) or open [the offline page](os-forge.html#workspace). From the complete package directory, use Python 3.10 or newer to make a fictional studio in a **new** sibling directory.

```sh
python scripts/try_example.py --target ../Forma-Demo
python scripts/forge.py verify --target ../Forma-Demo
```

The first command refuses existing directories. On a restricted host, choose a new absolute path inside a writable workspace if the parent folder is unavailable. It adds example records after installation. Verification reports those local edits separately. Add `--lang es` to the first command for a Spanish start guide. The case records use English.

Open the new directory in a fresh assistant with file access. Ask only “Which River Pavilion façade was approved? Who owns the next check and when?” Then inspect its answer.

| Follow the route | What you should find |
| --- | --- |
| AGENTS.md → MAPA.md | The entry sends every assistant to the same project index. CLAUDE.md points to AGENTS.md. |
| 30_Projects → River Pavilion → MAPA.md | The project links to its rules, sources, decision, history and review. |
| CONTEXT.md | Mia owns the presentation. The project contract specifies exactly where to write. |
| Brief/Approval.md and Design/MAPA.md | Item 4 approves V2 on 12 May. V3, dated 14 May, is a draft. |
| Brief/Presentation.md | Mia will check for written V3 approval by Thursday at noon. Keep V2 available for Friday. |
| Deliverables/Facade-review.md | The saved summary links to both the approval and the next check. |

To try the work yourself, run `python scripts/try_example.py --start-only --target ../Forma-Exercise`. This generates the brief, designs and budget without the review or answer. Ask an assistant to save a short final review named `Facade-review.md` in the agreed location. Ask a second session to find and update it from the map. Check that there is one current review, the source links open, and no duplicate was created in the root or a checkpoint.

## Adapt the configuration

Copy [the example configuration](forma.example.json) into the company's own Intake directory, outside the public package. Replace all fictional names and areas. Start small. A practice might keep client jobs under `Active work/Commissions` and its issued files under `Issued plans`.

```json
{
  "owner": "Example practice",
  "workspace_type": "company",
  "entry_language": "en",
  "areas": [
    {
      "path": "Active work/Commissions",
      "label": "Projects",
      "purpose": "Design approvals and client deliverables",
      "owner": "Studio director",
      "projects": [
        {
          "path": "Courtyard",
          "owner": "Project lead",
          "outcome": "Review the approved concept",
          "routes": {"deliverables": "Issued plans", "drafts": "Working drawings"}
        }
      ]
    }
  ]
}
```

- Set `workspace_type` to `company` and supply the agreed `areas`. Personal configurations use `domains` and default to `personal` when the type is absent. Keep workspace types separate.
- Each area needs a relative `path` and a plain-language `purpose`. Labels, owners and projects are optional. Paths use forward slashes. Projects belong under their area. Keep area and project paths distinct. Avoid operating-system reserved names, traversal, aliases and case-only differences.
- Project routes are relative to the project. Defaults are `Deliverables/`, `Drafts/`, `Decisions.md` and `_meta/BITACORA.md`. Set `deliverables`, `drafts`, `decisions` or `history` in the project’s `routes` to retain local conventions. Create only the records needed for real work.
- For an existing source inventory, follow the [Intake and deployment procedure](build.md). Preview before applying. Existing original files stay where they are. If new controls collide with existing ones, leave the originals intact. Render into a separate empty directory and use the owner-approved merge procedure to incorporate only missing links and rules. Never create a second live tree or treat unmanaged files as installer-owned.
- If you are upgrading a previous personal installation used as a business workspace, preview a **separate** company structure. Resolve the active root with the business owner and review mappings before migration. The installer never converts a workspace in place.

## What survives a change of assistant?

The project map links to the latest result. The history records verified work and its date. Local decisions and lessons stay in the project, with approval evidence and any remaining action. Reusable lessons go in `00_System/Memory/` with a link back to their source and their limits. A role card identifies a responsibility. It does not run an agent or save a conversation.

A requested company handoff belongs in `_agents/checkpoints/` at the company root. It points to the current work. Before resuming, reopen that work and check what actually happened. Saving a result does not export a chat. Switching tools requires a shared, authorized folder and an assistant that reads the entry.

## Español

[Ver el recorrido](https://jtcorthorn.github.io/os-forge/?lang=es&mode=company#workspace). Para practicar, ejecuta `python scripts/try_example.py --lang es --target ../Forma-Prueba` desde el paquete completo. Abre la nueva carpeta en otro chat y pregunta «¿Qué fachada aprobó el cliente de River Pavilion y qué falta comprobar?». Debe encontrar la V2, distinguir la V3 en borrador y señalar que Mia revisará la autorización escrita el jueves al mediodía.

Para tu empresa, pide al asistente que adapte el mapa a las carpetas, responsables y permisos existentes. Define los destinos antes de guardar. Conserva los originales. Prueba una segunda sesión desde la carpeta autorizada y comprueba que encuentra el mismo archivo. El ejemplo es ficticio y nunca se instala como parte de tu empresa.
