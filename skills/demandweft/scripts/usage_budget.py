#!/usr/bin/env python3
"""Compare scenarios for one period of a flat fee plus each started extra block."""

import json
from pathlib import Path
import re
import sys

from experiment_math import MAX_COUNT, MAX_INPUT_BYTES, MAX_MONEY, enum, integer, object_keys, parse_json


KEYS = {
    "schema_version", "data_kind", "billing_rule", "period", "currency", "tax_basis",
    "usage_unit", "base_minor", "included_units", "block_units", "block_price_minor",
    "budget_minor", "scenarios",
}


def compare(data):
    object_keys(data, KEYS, "input")
    integer(data["schema_version"], 1, 1, "schema_version")
    enum(data["data_kind"], ("synthetic", "estimate"), "data_kind")
    enum(data["billing_rule"], ("per_started_block",), "billing_rule")
    enum(data["period"], ("month", "year"), "period")
    enum(data["tax_basis"], ("before_tax", "including_tax"), "tax_basis")
    if not isinstance(data["currency"], str) or not re.fullmatch("[A-Z]{3}", data["currency"]):
        raise ValueError("currency must be three uppercase ASCII letters")
    unit = data["usage_unit"]
    if not isinstance(unit, str) or not unit.strip() or not unit.isprintable() or len(unit) > 64:
        raise ValueError("provide a usage_unit label of 1 to 64 printable characters")
    for key in ("base_minor", "budget_minor", "block_price_minor"):
        integer(data[key], 1 if key == "block_price_minor" else 0, MAX_MONEY, key)
    integer(data["included_units"], 0, MAX_COUNT, "included_units")
    integer(data["block_units"], 1, MAX_COUNT, "block_units")
    if type(data["scenarios"]) is not list or not 1 <= len(data["scenarios"]) <= 100:
        raise ValueError("provide 1 to 100 scenario totals for the same period")

    base, budget = data["base_minor"], data["budget_minor"]
    included, size, price = data["included_units"], data["block_units"], data["block_price_minor"]
    rows = []
    for index, units in enumerate(data["scenarios"]):
        integer(units, 0, MAX_COUNT, f"scenarios[{index}]")
        extra = max(0, units - included)
        blocks = (extra + size - 1) // size
        total = base + blocks * price
        rows.append({
            "units": units, "extra_blocks": blocks, "total_minor": total,
            "within_budget": total <= budget, "remaining_minor": budget - total,
        })

    # A plan that exceeds the budget at zero usage has no affordable quantity.
    maximum = None if base > budget else included + (budget - base) // price * size
    return {
        "interpretation": "demo_only" if data["data_kind"] == "synthetic" else "estimate_only",
        "assumptions": {key: value for key, value in data.items() if key != "scenarios"},
        "maximum_affordable_units": maximum,
        "scenarios": rows,
    }


def main():
    try:
        if len(sys.argv) != 2:
            raise ValueError("usage: usage_budget.py INPUT.json")
        with Path(sys.argv[1]).open("rb") as stream:
            raw = stream.read(MAX_INPUT_BYTES + 1)
        if len(raw) > MAX_INPUT_BYTES:
            raise ValueError("input exceeds 64 KiB")
        result = compare(parse_json(raw.decode("utf-8-sig")))
    except (OSError, ValueError) as error:
        print(json.dumps({"error": str(error)}))
        return 2
    print(json.dumps(result, allow_nan=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
