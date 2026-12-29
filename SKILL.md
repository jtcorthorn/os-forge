---
name: os-forge
description: Build or extend a personal or company operating system from authorized files. Organize originals into an ICM workspace, extract searchable evidence, integrate source-linked knowledge, and configure a general assistant with shared skills and add dedicated agents where needed. Use when someone wants a personal OS, a company OS or a shared folder-based workspace, or wants to continue an existing one.
---

# OS Forge

Build a personal or company OS around the owner's work. Use the bundled ICM Architect method to give their files, projects, businesses and routines clear routes, ownership and a way to grow.

## Existing OS

For an existing Forge workspace, read [the upgrade guide](references/update.md) first. Preview the skills update and show conflicts before applying. Never rebuild a customized workspace to install a method. Route “Aplica Yokoten” to [Yokoten](assets/blueprint/00_System/Skills/yokoten/SKILL.md) and “Ultimate Maintenance” to [OS maintenance](assets/blueprint/00_System/Skills/os-maintenance/SKILL.md).

## Start with a short setup conversation

Identify whether the requested workspace is personal or belongs to a company. Reuse known answers. For routine work, read the existing entry, maps and project contract and skip setup. For a new workspace or a structural change, show the proposed folders and filing rules before writing. Use the owner's language, with English as the default and Spanish available.

- For a personal workspace, offer only relevant areas such as finance, ventures, projects, learning or travel. Ask which to keep, rename, add or drop.
- For a [company workspace](references/company.md), ask what the company produces, how one assignment moves from request to delivery, what repeats, which existing folders the team uses, who owns each area and who can approve changes. Identify shared and restricted material. Propose company-specific areas based on the answers. Use a separate company root. The example studio is fictional and never a default.
- For both, resolve the root, existing conventions, authorized readers and writers, one first task and its source material. Ask only about unresolved choices that change the design or access. A clear request with agreed scope and structure is enough to proceed.

Show exactly where a draft, final result, decision, history entry and requested handoff will go. Use the team's existing destinations. Otherwise fill the [project contract](assets/blueprint/_templates/project/CONTEXT.md) with the defaults. Use the project map to reopen the result. Keep the root history for workspace changes. Every assistant starts from AGENTS.md. CLAUDE.md points to it. The assistant must actually read those files.

## Compose the methods

Start new work from the requested result and the owning area. Use the recipient's [playbook catalog](assets/blueprint/00_System/Playbooks/MAPA.md) to choose the first procedure, then load its applicable method in the assistant doing the work. Continue existing cases from their recorded route, answer simple lookups from the applicable source and use the owning area's contract when no playbook fits.

- **ICM Architect** is the structural foundation. Read the [bundled skill](assets/blueprint/00_System/Skills/icm-architect/SKILL.md), then its relevant form and migration references. Its MIT license travels with it. If the host already provides another version, choose and record one authority rather than silently mixing versions.
- **Agent Fleet** defines task routing and ownership. Read [the portable fleet method](assets/blueprint/00_System/Skills/agent-fleet/SKILL.md) to choose shared methods, optional specialist consultation or dedicated agents. One general assistant is the default.
- **OS maintenance** explains how to check routes, verify completed handoffs, preserve deliberate local conventions and rehearse recovery. Leave the [maintenance playbook](assets/blueprint/00_System/Skills/os-maintenance/SKILL.md) accessible from the owner's guide.
- For research, design, documents, spreadsheets, memory or recurring work, select only the relevant method from the [portable library](assets/blueprint/00_System/Skills/MAPA.md). These are on-demand methods, not dependencies that all need to be loaded or installed.

The supplied library makes the package self-contained. Standard skill folders use `SKILL.md`; links declare composition. Do not invent a host-specific automatic dependency resolver or claim a nested skill was automatically activated.

## Start with the owner and existing work

Resolve the target root and read its maps, contracts and rules before writing. Inspect the supplied sources and preserve useful existing records and generators. When a local convention differs from the starter, check the owner's contract and consumers that rely on it before proposing a change.

One authoritative home per fact. Company evidence belongs to that company; personal health, identity and finance remain in their personal domains. Unknown relationships stay unknown. Private sources, configs and extraction outputs stay in the recipient root, outside this public skill repository.

Read [build](references/build.md) for the end-to-end workflow; [organization](references/organization.md) for authorized physical moves; [extraction](references/extraction.md) for evidence processing. Follow the owner's existing authorization. A scaffold request alone does not authorize moves; an explicit reorganization request does. Prepare an exact migration map and recovery path before moving. Do not introduce repeated approval gates for already authorized technical steps.

## First useful implementation

For a new owner without a broader approved scope, start with one useful task and only its necessary sources. Keep originals in place. Use the current assistant with the matching playbook and shared skill when applicable. Generate the neutral scaffold, then finish one useful task before expanding the inventory, connecting accounts or provisioning dedicated agents. Adapt to the owner's existing commitments when a broader build or reorganization was explicitly requested.

Confirm actual read/write capability before promising construction. A chat-only surface can prepare a proposal or files for download, but cannot certify a local deployment. Keep each recipient's root and accounts separate, including within a family; sharing the neutral method grants no access to another person's records.

## Use the factory and deterministic tools

`assets/blueprint/` contains neutral maps, contracts, personal domains, templates, memory, portable methods and optional role guides. Use the [personal starter](assets/instance.example.json) or adapt the [company example](references/forma.example.json) in the owner’s Intake folder. Never copy the example organization into an unrelated company. Use the existing templates and maps for additional areas. Configure company routes and register only roles with assigned responsibilities.

Resolve every helper from this skill's absolute directory, regardless of shell working directory. `<skill>` and `<root>` in examples are notation, not executable values. Discover the host's Python, tools and models; never assume a particular drive, account or model.

| Need | Helper |
|---|---|
| Try a fictional studio in a new directory only | `scripts/try_example.py` |
| Preview/apply a conflict-aware deployment | `scripts/forge.py` |
| Inventory explicitly named originals | `scripts/inventory.py` |
| Preview/back up/relocate an exact file plan | `scripts/relocate_sources.py` |
| Compare inventory with actual original bytes | `scripts/verify_sources.py` |
| Extract text and stored spreadsheet cells | `scripts/extract_sources.py` |
| Recover sparse XLSX cells | `scripts/extract_sparse_xlsx.py` |
| Search bounded excerpts with source locators/hashes | `scripts/search_extracted.py` |

See [runtime requirements](references/runtime.md). Use deterministic helpers for mass processing; reserve model context for domain judgment and source-based synthesis. Delegate only when authorized and useful; one writer per scope. Preserve originals and prior controls. No deduplication/deletion, business-model recalculation, external publication, account connection or scheduler activation is implied.

## Accept and deliver

Deliver `EMPIEZA_AQUI.md` as the owner's short operating guide. Add their actual areas, where to put new material, how to choose a playbook, how to resume their first task and how to use the maintenance and Agent Fleet methods. Link working paths in the recipient OS. Include a knowledge entry, an assistant and capability entry, reproducible local search and concise coverage. Link claims to the dated original and its exact locator. Keep proposals, unsigned drafts, historical reports, stored calculations and current confirmed facts distinct.

Require original-byte verification for supplied originals, active navigation and one useful task walk. With no supplied files, record that coverage explicitly and complete an owner-chosen task without inventing personal facts. A new session should find the saved result through the entry and domain map, without a hint containing its exact path; if no new session is available, record continuation as unverified. Reopen only for a changed requirement or material new evidence. Do not hold a useful first implementation for historical cleanup or optional fleet expansion. Probe direct skill selection, context boundaries and any specialist handoff the owner needs. Record warm smoke checks, fresh-session behavior and real task results separately.

Before retrying an interrupted installation, inspect verification status and repeat the same preview with the same inputs. Reconcile changes before applying. A partial deployment never counts as complete. Report inventory, extraction, interpretation, runtime adoption and effective access separately. Images, scans, video and inaccessible pointers remain explicit gaps. Append the owning `_meta/BITACORA.md`, then close. Later intake processes only new/changed owner inputs, updates affected knowledge and preserves prior decisions.
