"""Compute figures from a CSV or JSON file and print them with a figures block.

Stdlib only, read-only, writes nothing. Run with `python -I`.

Examples:
    python -I figures.py sales.csv --sum amount_net --count
    python -I figures.py sales.csv --sum amount_net --group-by category \
        --where "business_day=2026-12-19" --where "terminal!=4"
    python -I figures.py lines.json --ratio cost_net:amount_net --group-by dish

Numbers accept Czech formatting ("48 312,40", "31,2 %", "1 200 Kč").
Rows whose value cannot be read are counted and reported, never treated as 0.
Exit code 2 when the input cannot be read or a named column does not exist.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import OrderedDict
from decimal import Decimal, InvalidOperation
from pathlib import Path

_STRIP = re.compile(r"[\s  ]|Kč|CZK|%", re.IGNORECASE)


def parse_number(raw: object) -> Decimal | None:
    """A Decimal from a number or a Czech/English formatted string, or None if absent/unreadable."""

    if raw is None:
        return None
    if isinstance(raw, bool):
        return None
    if isinstance(raw, (int, float)):
        return Decimal(str(raw))
    text = _STRIP.sub("", str(raw))
    if not text:
        return None
    if "," in text and "." in text:
        text = text.replace(".", "").replace(",", ".") if text.rfind(",") > text.rfind(".") else text.replace(",", "")
    else:
        text = text.replace(",", ".")
    try:
        return Decimal(text)
    except InvalidOperation:
        return None


def load_rows(path: Path) -> list[dict[str, object]]:
    if path.suffix.lower() == ".json":
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        if isinstance(data, dict):
            for key in ("rows", "items", "data", "results"):
                if isinstance(data.get(key), list):
                    data = data[key]
                    break
        if not isinstance(data, list):
            raise ValueError("JSON must be a list of objects, or an object with rows/items/data/results")
        return [row for row in data if isinstance(row, dict)]
    raw = path.read_text(encoding="utf-8-sig")
    try:
        dialect = csv.Sniffer().sniff(raw[:4096], delimiters=",;\t")
    except csv.Error:
        dialect = csv.excel
    return list(csv.DictReader(raw.splitlines(), dialect=dialect))


def matches(row: dict[str, object], conditions: list[tuple[str, str, str]]) -> bool:
    for column, op, value in conditions:
        cell = "" if row.get(column) is None else str(row.get(column)).strip()
        if op == "=" and cell != value:
            return False
        if op == "!=" and cell == value:
            return False
    return True


def parse_where(items: list[str]) -> list[tuple[str, str, str]]:
    out = []
    for item in items:
        if "!=" in item:
            column, value = item.split("!=", 1)
            out.append((column.strip(), "!=", value.strip()))
        elif "=" in item:
            column, value = item.split("=", 1)
            out.append((column.strip(), "=", value.strip()))
        else:
            raise ValueError(f"--where needs column=value or column!=value, got {item!r}")
    return out


def fmt(value: Decimal | None) -> str:
    if value is None:
        return "chybí"
    quantised = value.quantize(Decimal("0.01"))
    whole, _, frac = f"{quantised:.2f}".partition(".")
    sign = "-" if whole.startswith("-") else ""
    whole = whole.lstrip("-")
    groups = []
    while whole:
        groups.insert(0, whole[-3:])
        whole = whole[:-3]
    return f"{sign}{' '.join(groups) or '0'},{frac}"


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("file", type=Path)
    parser.add_argument("--sum", action="append", default=[], metavar="COLUMN")
    parser.add_argument("--ratio", action="append", default=[], metavar="NUM:DEN")
    parser.add_argument("--count", action="store_true")
    parser.add_argument("--group-by", metavar="COLUMN")
    parser.add_argument("--where", action="append", default=[], metavar="COL=VAL|COL!=VAL")
    args = parser.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")

    try:
        rows = load_rows(args.file)
        conditions = parse_where(args.where)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    columns = set().union(*(row.keys() for row in rows)) if rows else set()
    needed = set(args.sum) | {part for r in args.ratio for part in r.split(":", 1)}
    needed |= {c for c, _, _ in conditions}
    if args.group_by:
        needed.add(args.group_by)
    missing = sorted(c for c in needed if c not in columns)
    if missing:
        print(f"ERROR: column(s) not in file: {', '.join(missing)}. Columns: {', '.join(sorted(columns))}", file=sys.stderr)
        return 2
    for ratio in args.ratio:
        if ":" not in ratio:
            print(f"ERROR: --ratio needs NUM:DEN, got {ratio!r}", file=sys.stderr)
            return 2

    selected = [row for row in rows if matches(row, conditions)]
    groups: OrderedDict[str, list[dict[str, object]]] = OrderedDict()
    if args.group_by:
        for row in selected:
            key = row.get(args.group_by)
            groups.setdefault("(prázdné)" if key in (None, "") else str(key), []).append(row)
    groups["CELKEM"] = selected

    filter_text = "; ".join(f"{c}{op}{v}" for c, op, v in conditions) or "bez filtru"
    figures: list[tuple[str, str, str, str]] = []
    for name, group in groups.items():
        prefix = "" if name == "CELKEM" else f"{name}: "
        if args.count or not (args.sum or args.ratio):
            figures.append((f"{prefix}počet řádků", str(len(group)), f"{len(group)} rows", filter_text))
        for column in args.sum:
            values = [parse_number(row.get(column)) for row in group]
            readable = [v for v in values if v is not None]
            unreadable = len(values) - len(readable)
            total = sum(readable, Decimal(0)) if readable else None
            source = f"{len(readable)} rows" + (f", {unreadable} missing or unreadable (excluded, not zero)" if unreadable else "")
            figures.append((f"{prefix}součet {column}", fmt(total), source, filter_text))
        for ratio in args.ratio:
            num_col, den_col = ratio.split(":", 1)
            pairs = [(parse_number(r.get(num_col)), parse_number(r.get(den_col))) for r in group]
            usable = [(n, d) for n, d in pairs if n is not None and d is not None]
            num = sum((n for n, _ in usable), Decimal(0))
            den = sum((d for _, d in usable), Decimal(0))
            value = "chybí (jmenovatel 0)" if not usable or den == 0 else f"{fmt(num / den * 100)} %"
            skipped = len(pairs) - len(usable)
            source = f"{len(usable)} rows" + (f", {skipped} without both values (excluded)" if skipped else "")
            figures.append((f"{prefix}{num_col} / {den_col}", value, source, filter_text))

    print("| Figure | Value | Computed from | Filter or query |")
    print("|---|---|---|---|")
    for figure in figures:
        print("| " + " | ".join(figure) + " |")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
