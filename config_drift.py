"""Compare two JSON configuration snapshots with path-only output."""
import argparse
from decimal import Decimal
import json
from pathlib import Path
import re


def pointer(path, token):
    token = str(token).replace("~", "~0").replace("/", "~1")
    return f"{path}/{token}"


def compare(before, after, ignored=(), path=""):
    if path in ignored:
        return
    if type(before) is not type(after):
        yield {"path": path, "change": "type-changed"}
    elif isinstance(before, dict):
        for key in sorted(before.keys() | after.keys()):
            child = pointer(path, key)
            if child in ignored:
                continue
            if key not in before:
                yield {"path": child, "change": "added"}
            elif key not in after:
                yield {"path": child, "change": "removed"}
            else:
                yield from compare(before[key], after[key], ignored, child)
    elif isinstance(before, list):
        for index in range(max(len(before), len(after))):
            child = pointer(path, index)
            if child in ignored:
                continue
            if index >= len(before):
                yield {"path": child, "change": "added"}
            elif index >= len(after):
                yield {"path": child, "change": "removed"}
            else:
                yield from compare(before[index], after[index], ignored, child)
    elif before != after:
        yield {"path": path, "change": "modified"}


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON object key")
        result[key] = value
    return result


def reject_constant(_):
    raise ValueError("Expected a finite JSON number")


def load(path):
    with path.open(encoding="utf-8") as source:
        return json.load(source, object_pairs_hook=unique_object, parse_constant=reject_constant,
                         parse_int=Decimal, parse_float=Decimal)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("current", type=Path)
    parser.add_argument("--ignore", action="append", default=[], metavar="POINTER")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    args = parser.parse_args()
    if any(not re.fullmatch(r"(?:/(?:[^~/]|~[01])*)*", path) for path in args.ignore):
        parser.error("Each ignored path must be a valid JSON Pointer.")
    try:
        changes = list(compare(load(args.baseline), load(args.current), set(args.ignore)))
    except (OSError, ValueError, ArithmeticError, RecursionError) as error:
        parser.exit(2, f"{error}\n")
    if args.format == "json":
        print(json.dumps(changes, indent=2))
    elif changes:
        for change in changes:
            print(change["change"], json.dumps(change["path"]))
    else:
        print("No drift detected.")
    return int(bool(changes))


if __name__ == "__main__":
    raise SystemExit(main())
