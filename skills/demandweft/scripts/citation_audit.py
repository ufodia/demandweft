#!/usr/bin/env python3
"""Summarize AI answers or trace one claim through reviewer-declared sources."""
from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

from experiment_math import enum, integer, object_keys, parse_json


MAX_BYTES = 2 * 1024 * 1024
HOST = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?")
GROUP = ("engine", "locale", "prompt")
SUPPORT = ("supported", "unsupported", "unverified")


def text(value, name):
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise ValueError(f"{name} needs nonempty text with no outer whitespace")
    return value


def check_citation(item, hosts, path):
    object_keys(item, {"url", "claim", "support", "evidence"}, path)
    text(item["claim"], f"{path}.claim")
    text(item["evidence"], f"{path}.evidence")
    enum(item["support"], SUPPORT, f"{path}.support")
    url = text(item["url"], f"{path}.url")
    parts = urlsplit(url)
    if (parts.scheme not in ("https", "http") or parts.netloc.lower() not in hosts
            or any(ch.isspace() or ord(ch) < 32 or ch == "\\" for ch in url)):
        raise ValueError(f"{path}.url must be HTTP(S) on an exact target host without credentials or port")


def count_answer(row, hosts, path, counts):
    enum(row["brand"], ("absent", "mentioned", "recommended"), f"{path}.brand")
    if not isinstance(row["citations"], list):
        raise ValueError(f"{path}.citations must be an array")
    judgments = set()
    review = []
    for index, citation in enumerate(row["citations"]):
        check_citation(citation, hosts, f"{path}.citations[{index}]")
        judgments.add(citation["support"])
        if citation["support"] != "supported":
            review.append({
                "run_id": row["id"],
                "citation_index": index,
                "brand": row["brand"],
                "support": citation["support"],
            })

    counts["answered"] += 1
    counts["mentioned"] += row["brand"] != "absent"
    counts["recommended"] += row["brand"] == "recommended"
    counts["cited"] += bool(judgments)
    # A response can back one claim and misstate another. Keep both signals.
    for kind in judgments:
        counts[kind] += 1
    return review


def summarize(data):
    object_keys(data, {"schema_version", "data_kind", "date", "target", "hosts", "runs"}, "input")
    integer(data["schema_version"], 1, 1, "schema_version")
    enum(data["data_kind"], ("synthetic", "observed"), "data_kind")
    text(data["target"], "target")
    when = text(data["date"], "date")
    if date.fromisoformat(when).isoformat() != when:
        raise ValueError("date must use YYYY-MM-DD")
    hosts = data["hosts"]
    if not isinstance(hosts, list) or not hosts:
        raise ValueError("hosts must be a nonempty array")
    for host in hosts:
        if not all(HOST.fullmatch(label) for label in text(host, "host").split(".")):
            raise ValueError("use lowercase ASCII hostnames")
    if not isinstance(data["runs"], list) or not data["runs"]:
        raise ValueError("runs must be a nonempty array")

    seen = set()
    groups = defaultdict(Counter)
    review = []
    ownership_review = []
    for index, row in enumerate(data["runs"]):
        path = f"runs[{index}]"
        if not isinstance(row, dict):
            raise ValueError(f"{path} must be an object")
        status = row.get("status")
        enum(status, ("answered", "skipped", "failed"), f"{path}.status")
        fields = {"brand", "citations"} if status == "answered" else {"reason"}
        if status == "answered" and "unresolved_ownership_reason" in row:
            fields.add("unresolved_ownership_reason")
            text(row["unresolved_ownership_reason"], f"{path}.unresolved_ownership_reason")
        object_keys(row, {"id", "status", *GROUP} | fields, path)
        run_id = text(row["id"], f"{path}.id")
        if run_id in seen:
            raise ValueError(f"{path}.id duplicates an earlier run")
        seen.add(run_id)
        key = tuple(text(row[name], f"{path}.{name}") for name in GROUP)
        counts = groups[key]
        if status == "answered":
            review.extend(count_answer(row, hosts, path, counts))
            if "unresolved_ownership_reason" in row:
                # One confirmed target citation settles the answer even if another link is opaque.
                confirmed = bool(row["citations"])
                counts["unknown_ownership"] += not confirmed
                ownership_review.append({"run_id": run_id, "confirmed_target_citation": confirmed})
        else:
            text(row["reason"], f"{path}.reason")
            counts[status] += 1

    report = {key: value for key, value in data.items() if key != "runs"}
    report["interpretation"] = "demo_only" if data["data_kind"] == "synthetic" else "reviewer_labels_only"
    report["review"] = review
    report["ownership_review"] = ownership_review
    report["groups"] = []
    for key, counts in sorted(groups.items()):
        answered = counts["answered"]
        group = dict(zip(GROUP, key))
        for status in ("answered", "failed", "skipped"):
            group[status] = counts[status]
        group["answers"] = {
            metric: {"count": counts[metric], "rate": counts[metric] / answered if answered else None}
            for metric in ("mentioned", "recommended", "cited", *SUPPORT)
        }
        decidable = answered - counts["unknown_ownership"]
        group["ownership"] = {
            "confirmed": counts["cited"],
            "not_cited": decidable - counts["cited"],
            "unknown": counts["unknown_ownership"],
            "decidable": decidable,
            "cited_rate_when_decidable": counts["cited"] / decidable if decidable else None,
        }
        report["groups"].append(group)
    return report


def trace_claim(data):
    """Resolve each declared source to an origin, an unknown basis or a loop."""
    object_keys(data, {"schema_version", "data_kind", "claim", "sources"}, "input")
    integer(data["schema_version"], 1, 1, "schema_version")
    enum(data["data_kind"], ("synthetic", "observed"), "data_kind")
    text(data["claim"], "claim")
    if not isinstance(data["sources"], list) or not data["sources"]:
        raise ValueError("sources must be a nonempty array")

    sources = {}
    parents = {}
    for index, row in enumerate(data["sources"]):
        path = f"sources[{index}]"
        if not isinstance(row, dict):
            raise ValueError(f"{path} must be an object")
        fields = {"id", "kind", "position", "evidence"}
        if row.get("kind") == "derivative":
            fields.add("parent")
        object_keys(row, fields, path)
        name = text(row["id"], f"{path}.id")
        if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,63}", name) or name in sources:
            raise ValueError(f"{path}.id needs a unique lowercase source key")
        enum(row["kind"], ("origin", "derivative", "untraced"), f"{path}.kind")
        enum(row["position"], ("supports", "contradicts", "unclear"), f"{path}.position")
        text(row["evidence"], f"{path}.evidence")
        if "parent" in row:
            parents[name] = text(row["parent"], f"{path}.parent")
        sources[name] = row
    if set(parents.values()) - sources.keys():
        raise ValueError("Each parent must refer to a listed source")

    # Memoize the endpoint of each walk. A chain entering a loop shares its
    # unresolved outcome, but only the repeated suffix belongs to the loop.
    endpoint = {}
    loops = {}
    for start in sources:
        route = {}
        node = start
        while node in parents and node not in endpoint and node not in route:
            route[node] = len(route)
            node = parents[node]
        if node in route:
            members = sorted(list(route)[route[node]:])
            node = members[0]
            loops[node] = members
        root = endpoint.get(node, node)
        endpoint.update(dict.fromkeys(route, root))
        endpoint[start] = root

    groups = defaultdict(list)
    changes = []
    for name in sorted(sources):
        groups[endpoint[name]].append(name)
        if name in parents and sources[name]["position"] != sources[parents[name]]["position"]:
            changes.append({"id": name, "parent": parents[name]})
    origins, untraced, cycles = [], [], []
    for root, names in sorted(groups.items()):
        if root in loops:
            cycles.append({"members": loops[root], "dependents": sorted(set(names) - set(loops[root]))})
        elif sources[root]["kind"] == "untraced":
            untraced.extend(names)
        else:
            origins.append({"id": root, "position": sources[root]["position"],
                            "derivatives": [name for name in names if name != root]})
    return {
        "schema_version": 1, "data_kind": data["data_kind"],
        "interpretation": "demo_only" if data["data_kind"] == "synthetic" else "reviewer_labels_only",
        "origins": origins, "untraced": sorted(untraced), "cycles": cycles, "position_changes": changes,
    }


def main():
    try:
        trace = len(sys.argv) == 3 and sys.argv[1] == "--trace"
        if not trace and len(sys.argv) != 2:
            raise ValueError("usage: citation_audit.py [--trace] INPUT.json")
        with Path(sys.argv[-1]).open("rb") as stream:
            raw = stream.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            raise ValueError("input exceeds 2 MiB")
        data = parse_json(raw.decode("utf-8-sig"))
        result = trace_claim(data) if trace else summarize(data)
    except (OSError, ValueError) as exc:
        print(json.dumps({"error": str(exc)}))
        return 2
    print(json.dumps(result, allow_nan=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
