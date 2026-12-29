"""Read-only Forge inventory and optional local handoff and restore checks."""
import argparse
import hashlib
import json
import shutil
import tempfile
from pathlib import Path


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def check(root, source=None, received=None, restore=None):
    root = Path(root).resolve(strict=True)
    def local(name):
        path = root / name
        if Path(name).is_absolute() or ".." in Path(name).parts or path.resolve() != path or not path.is_file():
            raise ValueError("Expected a direct relative file")
        return path
    report = dict(checked=0, missing=[], edited=[], unknown=[], currency="unknown",
                  handoff_bytes="unknown", restore_bytes="unknown", recipient_access="unknown")
    try:
        data = json.loads(local("_meta/forge-manifest.json").read_text(encoding="utf-8-sig"))
        if not isinstance(data["files"], dict) or "MAPA.md" not in data["files"]:
            raise ValueError
        for name, item in data["files"].items():
            try:
                path = root / name
                if Path(name).is_absolute() or ".." in Path(name).parts or path.resolve() != path:
                    raise ValueError
                try:
                    value = digest(local(name))
                except ValueError:
                    path.stat()
                    raise
                if value != item["sha256"]:
                    report["edited"].append(name)
                report["checked"] += 1
            except FileNotFoundError:
                report["missing"].append(name)
            except (OSError, ValueError, KeyError, TypeError, RuntimeError):
                report["unknown"].append(name)
    except (OSError, ValueError, KeyError, TypeError, RuntimeError):
        report["unknown"].append("manifest")
    if (root / "_meta/forge-pending.json").exists():
        report["unknown"].append("unfinished deployment")
    for key, name in (("handoff_bytes", received), ("restore_bytes", restore)):
        if not name:
            continue
        try:
            expected = digest(local(source))
            if key == "restore_bytes":
                with tempfile.TemporaryDirectory() as tmp:
                    actual = digest(Path(shutil.copyfile(local(name), Path(tmp)/"copy")))
            else:
                actual = digest(local(name))
            report[key] = "match" if actual == expected else "different"
        except (OSError, TypeError, ValueError, RuntimeError):
            report["unknown"].append(key)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root")
    for flag in ("source", "received", "restore"):
        parser.add_argument("--" + flag)
    result = check(**vars(parser.parse_args()))
    print(json.dumps(result, indent=2))
    if result["missing"] or result["unknown"] or "different" in result.values():
        raise SystemExit(2)
