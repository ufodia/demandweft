#!/usr/bin/env python3
"""Compare one period of started blocks, volume prices or graduated prices."""

import json
from pathlib import Path
import re
import sys

from experiment_math import MAX_COUNT, MAX_INPUT_BYTES, MAX_MONEY, enum, integer, object_keys, parse_json


COMMON_KEYS = {
    "schema_version", "data_kind", "billing_rule", "period", "currency", "tax_basis",
    "usage_unit", "base_minor", "budget_minor", "scenarios",
}
BLOCK_KEYS = {"included_units", "block_units", "block_price_minor"}


def compare(data):
    rule = data.get("billing_rule") if isinstance(data, dict) else None
    enum(rule, ("per_started_block", "volume", "graduated"), "billing_rule")
    tiered = rule != "per_started_block"
    object_keys(data, COMMON_KEYS | ({"tiers"} if tiered else BLOCK_KEYS), "input")
    integer(data["schema_version"], 1, 1, "schema_version")
    enum(data["data_kind"], ("synthetic", "estimate"), "data_kind")
    enum(data["period"], ("month", "year"), "period")
    enum(data["tax_basis"], ("before_tax", "including_tax"), "tax_basis")
    if not isinstance(data["currency"], str) or not re.fullmatch("[A-Z]{3}", data["currency"]):
        raise ValueError("currency must be three uppercase ASCII letters")
    unit = data["usage_unit"]
    if not isinstance(unit, str) or not unit.strip() or not unit.isprintable() or len(unit) > 64:
        raise ValueError("provide a usage_unit label of 1 to 64 printable characters")
    for key in ("base_minor", "budget_minor"):
        integer(data[key], 0, MAX_MONEY, key)
    if type(data["scenarios"]) is not list or not 1 <= len(data["scenarios"]) <= 100:
        raise ValueError("provide 1 to 100 scenario totals for the same period")
    for index, units in enumerate(data["scenarios"]):
        integer(units, 0, MAX_COUNT, f"scenarios[{index}]")
    return {
        "interpretation": "demo_only" if data["data_kind"] == "synthetic" else "estimate_only",
        "assumptions": {key: value for key, value in data.items() if key != "scenarios"},
        **(compare_tiers(data) if tiered else compare_blocks(data)),
    }


def compare_blocks(data):
    integer(data["included_units"], 0, MAX_COUNT, "included_units")
    integer(data["block_units"], 1, MAX_COUNT, "block_units")
    integer(data["block_price_minor"], 1, MAX_MONEY, "block_price_minor")
    base, budget = data["base_minor"], data["budget_minor"]
    included, size, price = data["included_units"], data["block_units"], data["block_price_minor"]
    rows = []
    for units in data["scenarios"]:
        extra = max(0, units - included)
        blocks = (extra + size - 1) // size
        total = base + blocks * price
        rows.append({
            "units": units, "extra_blocks": blocks, "total_minor": total,
            "within_budget": total <= budget, "remaining_minor": budget - total,
        })

    # A plan that exceeds the budget at zero usage has no affordable quantity.
    maximum = None if base > budget else included + (budget - base) // price * size
    return {"maximum_affordable_units": maximum, "scenarios": rows}


def price_bands(data):
    """Yield inclusive bounds, cost at the lower bound and cost per further unit."""
    tiers = data["tiers"]
    if type(tiers) is not list or not 2 <= len(tiers) <= 100:
        raise ValueError("provide 2 to 100 tiers, ending with an open tier")
    start, carried = 0, data["base_minor"]
    for index, tier in enumerate(tiers):
        path = f"tiers[{index}]"
        object_keys(tier, {"up_to", "unit_price_minor"}, path)
        end, rate = tier["up_to"], tier["unit_price_minor"]
        integer(rate, 0, MAX_MONEY, path + ".unit_price_minor")
        if index == len(tiers) - 1:
            if end is not None:
                raise ValueError("the final up_to must be null")
        else:
            integer(end, max(1, start), MAX_COUNT, path + ".up_to")

        if data["billing_rule"] == "volume":
            first = data["base_minor"] + start * rate
        else:
            # Zero units pay only the base. Later bands start one unit past the previous end.
            first = carried + (rate if start else 0)
        yield start, end, first, rate
        if end is not None:
            carried = first + (end - start) * rate
            start = end + 1


def compare_tiers(data):
    budget = data["budget_minor"]
    bands = list(price_bands(data))
    ranges = []
    # Solve within each band. A volume discount can make a later band fit again.
    for start, end, first, rate in bands:
        if first > budget:
            continue
        through = end
        if rate:
            limit = start + (budget - first) // rate
            through = min(limit, end) if end is not None else limit
        if ranges and ranges[-1]["through_units"] == start - 1:
            ranges[-1]["through_units"] = through
        else:
            ranges.append({"from_units": start, "through_units": through})

    rows = []
    for units in data["scenarios"]:
        for start, end, first, rate in bands:
            if end is None or units <= end:
                total = first + (units - start) * rate
                rows.append({
                    "units": units, "total_minor": total,
                    "within_budget": total <= budget, "remaining_minor": budget - total,
                })
                break
    return {"affordable_ranges": ranges, "scenarios": rows}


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
