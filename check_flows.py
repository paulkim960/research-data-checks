"""Check a single series of daily digital asset transfers before publication."""

import argparse
import csv
import re
import sys
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path
from typing import TextIO

COLUMNS = ["date", "unit", "inflows", "outflows", "net_flow"]
AMOUNT = re.compile(r"-?[0-9]{1,18}(?:\.[0-9]{1,2})?")


def check(source: TextIO) -> list[str]:
    reader = csv.reader(source, strict=True)
    if next(reader, None) != COLUMNS:
        raise ValueError(f"expected header: {','.join(COLUMNS)}")

    first_line: dict[date, int] = {}
    findings = []
    line = reader.line_num + 1
    for row in reader:
        start = line
        line = reader.line_num + 1  # A quoted field can span multiple lines.
        if len(row) != len(COLUMNS):
            findings.append(f"line {start}: expected 5 fields, found {len(row)}")
            continue

        raw_day, unit, *amounts = row
        try:
            day = date.fromisoformat(raw_day)
            if day.isoformat() != raw_day:
                raise ValueError
        except ValueError:
            findings.append(f"line {start}: expected a valid YYYY-MM-DD date")
        else:
            if day in first_line:
                findings.append(
                    f"line {start}: duplicate {day} (first on line {first_line[day]})"
                )
            else:
                first_line[day] = start

        if unit != "USD":
            findings.append(f"line {start}: expected USD, found {unit!r}")

        invalid = [
            name for name, value in zip(COLUMNS[2:], amounts)
            if not AMOUNT.fullmatch(value)
        ]
        if invalid:
            findings.append(f"line {start}: invalid amount in {', '.join(invalid)}")
            continue

        inflows, outflows, net = map(Decimal, amounts)
        if inflows < 0 or outflows < 0:
            findings.append(f"line {start}: inflows and outflows must be nonnegative")
            continue
        expected = inflows - outflows
        if net != expected:
            findings.append(f"line {start}: net_flow is {net:.2f}, expected {expected:.2f}")

    if reader.line_num == 1:
        raise ValueError("no data rows")

    days = sorted(first_line)
    for before, after in zip(days, days[1:]):
        if (after - before).days > 1:
            first = before + timedelta(days=1)
            last = after - timedelta(days=1)
            span = str(first) if first == last else f"{first} through {last}"
            findings.append(
                f"lines {first_line[before]} and {first_line[after]}: missing {span}"
            )
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path)
    args = parser.parse_args()
    try:
        with args.csv_file.open(encoding="utf-8-sig", newline="") as source:
            findings = check(source)
    except (OSError, ValueError, csv.Error) as exc:
        print(f"Cannot check file: {exc}", file=sys.stderr)
        return 2
    if findings:
        print(*findings, sep="\n")
        return 1
    print("No issues found.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
