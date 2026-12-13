"""Score three handoff answers against a separate, owner-reviewed key. Read only."""
import argparse
import json
from pathlib import Path


KINDS = {"replay", "transfer", "exception"}
FIELDS = ("decision", "source", "pending")


def index(rows, *, key=False):
    if not isinstance(rows, list) or len(rows) != len(KINDS):
        raise ValueError("Provide three rows in each file.")
    required = {"case", *FIELDS}
    if key:
        required.add("kind")
    result = {}
    for row in rows:
        if not isinstance(row, dict) or set(row) != required:
            raise ValueError("Check the column names against the example.")
        if any(not isinstance(x, str) or not x.strip() or x != x.strip() for x in row.values()):
            raise ValueError("Use nonempty labels without surrounding spaces.")
        if row["case"] in result:
            raise ValueError("Each case must occur once.")
        result[row["case"]] = row
    if key and {r["kind"] for r in rows} != KINDS:
        raise ValueError("The key needs a replay, a transfer and an exception.")
    return result


def score(key, answers):
    expected = index(key, key=True)
    supplied = index(answers)
    if expected.keys() != supplied.keys():
        raise ValueError("The two sets of cases differ.")
    differences = {row["kind"]: [f for f in FIELDS if row[f] != supplied[name][f]]
                   for name, row in expected.items()}
    return {"status": "different" if any(differences.values()) else "match",
            "mismatched_fields": differences}


def example():
    key = [
        dict(case="A", kind="replay", decision="16-May", source="B2", pending="room"),
        dict(case="B", kind="transfer", decision="west", source="R2", pending="access"),
        dict(case="C", kind="exception", decision="east", source="S1", pending="guide"),
    ]
    answers = [{field: row[field] for field in ("case", *FIELDS)} for row in key]
    answers[2].update(decision="north", source="S2")
    return key, answers


def unique_object(pairs):
    obj = dict(pairs)
    if len(pairs) != len(obj):
        raise ValueError("Duplicate JSON field.")
    return obj


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo", action="store_true", help="Show a fictional overgeneralization")
    parser.add_argument("--key", type=Path)
    parser.add_argument("--answers", type=Path)
    args = parser.parse_args()
    if args.demo:
        if args.key or args.answers:
            parser.error("Use --demo alone.")
        key, answers = example()
        first = score(key, answers)
        corrected = [*answers[:2], dict(answers[2], decision="east", source="S1")]
        second = score(key, corrected)
        print(json.dumps(dict(key=key, answers=answers, first=first, corrected=second), indent=2))
        return 0 if first["status"] == "different" and second["status"] == "match" else 1
    if not args.key or not args.answers:
        parser.error("Provide --key and --answers, or use --demo.")
    try:
        if not args.key.is_file() or not args.answers.is_file() or args.key.samefile(args.answers):
            raise ValueError("Provide two different regular files.")
        def read(path):
            return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_object)
        result = score(read(args.key), read(args.answers))
    except (OSError, ValueError, RecursionError) as error:
        print(json.dumps({"status": "incomplete", "reason": type(error).__name__}))
        return 2
    print(json.dumps(result, indent=2))
    return 0 if result["status"] == "match" else 1


if __name__ == "__main__":
    raise SystemExit(main())
