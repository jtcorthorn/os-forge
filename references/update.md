# Update the skills in an existing OS

Unzip v2.2.1 outside the OS. Keep a restorable copy and pause other writers. Run from the package directory. Replace ../MyOS with the real root containing _meta/forge-manifest.json. Never point at a parent containing multiple workspaces.

```sh
python scripts/forge.py update --target "../MyOS"
python scripts/forge.py update --target "../MyOS" --apply
python scripts/forge.py verify --target "../MyOS"
```

The first command only previews. Check the target and every change. Run the second only after review. A conflict blocks the batch before any write. To retain all conflicting managed edits, preview again with --keep-local, then use the same option with --apply. Unmanaged collisions still block. Never remove an unknown file to clear a conflict. If there is no baseline, compare a separate clean build manually.

This updates 00_System/Skills only. Owner instructions, project records, custom areas and configuration stay in place. A kept file needs manual review of upstream changes. If you kept the catalog, add links to yokoten/SKILL.md and os-maintenance/SKILL.md yourself after review. A deliberate deletion stays absent and verify flags it. Check skills_version, locally_modified, missing_managed and pass. Open each method from the map in a fresh session. Host registration is separate.

Resume an interrupted application with the same package, target and flags. For rollback, stop other writers and restore the pre-update copy into a separate folder. Compare any later edits before switching back. The reported _archive/forge folder holds replaced originals and the old manifest only. It does not remove additions or replace a full backup.

## Actualizar sin perder personalizaciones

Descomprime Forge fuera del OS, guarda una copia recuperable y pausa otros editores. En los tres comandos de arriba sustituye ../MyOS por la raíz que contiene _meta/forge-manifest.json. Primero revisa la simulación. Aplica solo después de revisar y termina con verify.

Si hay conflictos, se detiene el lote. Para conservar todas las ediciones administradas, repite la simulación con --keep-local y después agrega --apply al mismo comando. Si hay archivos ajenos o falta el manifiesto, compara con una instalación limpia aparte. No borres archivos para desbloquear la actualización.

Solo cambia 00_System/Skills. Si conservas el catálogo personalizado, revisa e incorpora los enlaces a yokoten/SKILL.md y os-maintenance/SKILL.md. Revisa también los archivos omitidos o eliminados y abre ambos métodos en una sesión nueva. Si se interrumpe, repite el mismo comando. Para volver atrás restaura tu copia en otra carpeta y compara cambios posteriores. El archivo de Forge solo guarda originales reemplazados y el manifiesto anterior.
