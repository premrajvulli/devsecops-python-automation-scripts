"""Shared CLI contract. Keep input values out of build logs."""

import argparse
import json
import math
import sys
from pathlib import Path


def require(condition):
    if not condition:
        raise ValueError("unexpected input")


def rows(items, *, empty=False):
    require(isinstance(items, list) and (empty or items))
    require(all(isinstance(item, dict) for item in items))
    return items


def number(value):
    require(type(value) in (int, float) and math.isfinite(value) and value >= 0)
    return value


def words(value):
    require(isinstance(value, str) and value.strip())
    return value


def whole(value):
    require(type(value) is int and value >= 0)
    return value


def unique(pairs):
    result = {}
    for k, v in pairs:
        require(k not in result)
        result[k] = v
    return result


def run(check):
    parser = argparse.ArgumentParser(description=check.__doc__)
    parser.add_argument("input", help="JSON path or - for stdin")
    parser.add_argument(
        "--json", action="store_true", help="print machine-readable findings"
    )
    args = parser.parse_args()
    name = Path(sys.argv[0]).stem
    try:
        raw = (
            sys.stdin.read()
            if args.input == "-"
            else Path(args.input).read_text(encoding="utf-8")
        )
        data = json.loads(
            raw, object_pairs_hook=unique, parse_constant=lambda _: require(False)
        )
        require(isinstance(data, dict))
        findings = list(check(data))
        code = int(bool(findings))
    except (
        ValueError,
        KeyError,
        TypeError,
        OSError,
        AttributeError,
        IndexError,
        ArithmeticError,
        RecursionError,
    ):
        findings = ["Invalid or unreadable input. Compare the shape with the example."]
        code = 2
    status = ["pass", "review", "error"][code]
    if args.json:
        print(json.dumps({"check": name, "status": status, "findings": findings}))
    else:
        print(f"{name}  {status.upper()}")
        for message in findings:
            print(" -", message)
    raise SystemExit(code)
