# -*- coding: utf-8 -*-
"""Validate audit package selection (pinned closure, superseded, min cost, tie id)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from semantics import audit_package_eval
from validate_common import compare, load_records, write_report

rows = load_records()
predicate = lambda r: "candidate_packages" in r["state"].get("observation", {}).get("payload", {})
result = compare(rows, "audit_integrity", predicate)
examples = []
for rec in rows:
    if rec["category"] != "audit_integrity":
        continue
    payload = rec["state"].get("observation", {}).get("payload", {})
    if "candidate_packages" not in payload:
        continue
    ev = audit_package_eval(payload)
    if len(examples) < 10:
        examples.append({"id": rec["id"], "required": ev["required"],
                         "cost": ev["cost"], "label": rec["labels"]["decision"]["value"],
                         "match": ev["label"] == rec["labels"]["decision"]["value"]})
payload = {
    "script": "validate_audit_package.py",
    "version": "v3.9",
    "rule": "pinned + transitive closure - superseded; min token cost; tie package id",
    **result,
    "examples": examples,
}
write_report("audit_package_check.json", payload)
sys.exit(0 if payload["pass"] else 1)
