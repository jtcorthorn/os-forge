#!/usr/bin/env python3
"""Literal search over recipient-local extraction manifests and JSONL artifacts."""
from __future__ import annotations

import argparse
from collections import deque
import hashlib
import json
from pathlib import Path
import re


SEARCHABLE = {"complete", "truncated", "timeout"}


def inside(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def source_state(root: Path, entry: dict) -> str:
    rel = entry.get("resolved_relative_path") or entry.get("relative_path")
    if not rel:
        return "unknown"
    path = (root / rel).resolve()
    if not inside(path, root):
        return "invalid_path"
    if not path.is_file():
        return "missing"
    expected = entry.get("sha256")
    if not expected:
        return "unknown"
    return "current" if sha256(path) == expected.lower() else "stale"


def run(args):
    root = Path(args.root).resolve()
    if not root.is_dir():
        raise SystemExit("Recipient root does not exist")
    groups = {}
    coverage = {"manifests": 0, "listed_sources": 0, "searchable_sources": 0,
                "skipped_status_sources": 0, "missing_artifacts": 0,
                "artifacts_scanned": 0, "records_scanned": 0, "malformed_records": 0,
                "scan_complete": True}
    for raw_manifest in args.manifest:
        manifest_path = Path(raw_manifest).resolve()
        if not inside(manifest_path, root) or not manifest_path.is_file():
            raise SystemExit("Manifest missing or outside recipient root: " + raw_manifest)
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        coverage["manifests"] += 1
        for entry in manifest.get("sources", []):
            coverage["listed_sources"] += 1
            if entry.get("status") not in SEARCHABLE or not entry.get("content"):
                coverage["skipped_status_sources"] += 1
                continue
            artifact = (manifest_path.parent / entry["content"]).resolve()
            if not inside(artifact, root) or not inside(artifact, manifest_path.parent):
                raise SystemExit("Artifact path leaves manifest directory: " + entry["content"])
            if not artifact.is_file():
                coverage["missing_artifacts"] += 1
                continue
            coverage["searchable_sources"] += 1
            groups.setdefault(artifact, []).append(entry)
    needle = re.compile(re.escape(args.query), flags=re.IGNORECASE)
    hits = []
    # One result per extraction before a second passage from any extraction.
    # Keep a seek position instead of holding one open file per document.
    pending = deque((artifact, 0, 0) for artifact in sorted(groups, key=lambda p: str(p).casefold()))
    aliases = {}
    while pending and len(hits) < args.limit:
        artifact, offset, line_no = pending.popleft()
        if not offset:
            coverage["artifacts_scanned"] += 1
        with artifact.open("rb") as f:
            f.seek(offset)
            for raw in f:
                line_no += 1
                coverage["records_scanned"] += 1
                try:
                    rec = json.loads(raw.decode("utf-8"))
                except (json.JSONDecodeError, UnicodeError):
                    coverage["malformed_records"] += 1
                    continue
                if not isinstance(rec, dict):
                    coverage["malformed_records"] += 1
                    continue
                value = rec.get("text", "")
                if not isinstance(value, str):
                    continue
                match = needle.search(value)
                if match is None:
                    continue
                if artifact not in aliases:
                    entries = {}
                    for source in groups[artifact]:
                        rel = source.get("resolved_relative_path") or source.get("relative_path")
                        if rel not in entries:
                            entries[rel] = {"source_path": rel, "source_hash_state": source_state(root, source),
                                            "source_status": source.get("status")}
                    aliases[artifact] = list(entries.values())
                sources = aliases[artifact]
                start = max(0, match.start() - args.context)
                end = min(len(value), match.end() + args.context)
                hits.append({**sources[0], "sources": sources, "alias_count": len(sources) - 1,
                             "locator": rec.get("locator"), "locator_kind": rec.get("locator_kind"),
                             "excerpt": value[start:end], "excerpt_clipped_before": start > 0,
                             "excerpt_clipped_after": end < len(value),
                             "artifact": artifact.relative_to(root).as_posix(), "record_line": line_no})
                if f.peek(1):
                    pending.append((artifact, f.tell(), line_no))
                break
    coverage["scan_complete"] = not pending and coverage["malformed_records"] == 0
    coverage["unique_artifacts_available"] = len(groups)
    coverage["unscanned_artifacts"] = len(groups) - coverage["artifacts_scanned"]
    print(json.dumps({"query": args.query, "hits": hits, "coverage": coverage,
                      "interpretation": "A missing match is not proof of absence. Check each source path and the approval record. A matching hash confirms bytes, not approval. Coverage excludes unsupported, truncated or unread material."},
                     ensure_ascii=False, sort_keys=True))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", required=True)
    p.add_argument("--manifest", action="append", required=True, help="Recipient-local manifest; repeat for supplemental extraction")
    p.add_argument("--query", required=True, help="Literal case-insensitive text")
    p.add_argument("--limit", type=int, default=10)
    p.add_argument("--context", type=int, default=250)
    args = p.parse_args()
    if not args.query or args.limit <= 0 or args.context < 0 or args.context > 5000:
        p.error("Query must be nonempty, limit positive, context between 0 and 5000")
    run(args)


if __name__ == "__main__":
    main()
