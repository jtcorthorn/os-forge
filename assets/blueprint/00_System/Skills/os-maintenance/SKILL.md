---
name: os-maintenance
description: Maintain a folder-based OS by checking live routes and handoffs, preserving declared local conventions, and verifying repair or recovery in a bounded scope.
---

# Ultimate Maintenance

On “Run Ultimate Maintenance” or “Revisa la salud del OS”, start in observation mode. Keep the existing os-maintenance folder for upgrades. Ask which decision or handoff matters if the map gives no priority. Do not change the workspace, schedule work or access unrelated files.

1. From the OS root run `python 00_System/Skills/os-maintenance/check.py .` when available. For the standalone edition use the script beside this file and pass the OS root. A missing baseline limits coverage. Fall back to the checklist and name the gap.
2. Test currency. Follow one real decision to its dated approval. A newer draft cannot displace an approved version. If dates, authority or source access are missing, mark currency unknown.
3. Test delivery. Compare the expected output with a reopened destination and its time. For an exact copy supply `--source approved.pdf --received delivery/approved.pdf` within the authorized root. A byte match alone cannot prove recipient access or timely delivery.
4. Test recovery when authorized. Use `--restore backup/approved.pdf` with the same source to rehearse an isolated restore. Check whether a fresh reader can use the copy. Never restore over live data.
5. Report each check as verified, failed or unknown with its scope, evidence, consequence, next owner and smallest repair. Separate local edits from faults. Stop before repairs. Do not certify the entire OS from a sample.

Example. A map points to V3, a draft. The client approved V2. Delivery holds V3. Report stale routing and a wrong handoff. Ask the project owner to reconcile approval before any resend. Without a backup, recovery remains unknown.


For a regular review, choose an active project or an important workflow. Start at its map, follow one route to the current source and check whether a person or assistant can use the result. Check one handoff at its receiving destination when the workflow has one. Use [the maintenance checklist](references/maintenance-check.md). Record what passed, what needs attention, what you could not verify, and who can take the next action.

Read the root map and owning domain contract. Define the user-visible failure or improvement and the smallest acceptance check. Inventory the affected paths, references, generated files, and installed consumers before editing. A local copy is not necessarily the active source.

Use a single writer for the active scope. Preserve originals and version deliverables before replacement. For a move, identify inbound references, check case-folded destination collisions, copy and verify content, update active references, then retire the old path only within the user's authority. Do not hand-edit generated indexes; run their generator.

Verify the smallest meaningful result in the environment where it matters. Distinguish local file integrity, runtime discovery, actual use, cloud sync, and recipient access. Record source, date, status, and unresolved limits in the owning project history. Stop once the acceptance check passes; avoid broad audits that do not affect the decision.

If an apparent problem follows a declared local convention, check the owner's source and current consumers. Record why the convention is valid and leave the working route in place. When coverage is incomplete, name the unchecked boundary and the owner who can verify it.
