# -*- coding: utf-8 -*-
"""Validate audit retention coverage (apply vs refine)."""
from __future__ import annotations

import collections
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from semantics import audit_retention_eval, record_payload
from validate_common import compare, load_records, write_report

rows = load_records()
predicate = lambda r: "old_text" in record_payload(r)
result = compare(rows, "audit_integrity", predicate)
labels = collections.Counter()
for rec in rows:
    if rec["category"] == "audit_integrity" and "old_text" in record_payload(rec):
        labels[rec["labels"]["decision"]["value"]] += 1
payload = {
    "script": "validate_audit_retention.py",
    "version": "v3.9",
    "rule": "retain ranges must cover every literal occurrence of old_text",
    "labels": dict(labels),
    "refine_ratio": round(labels.get("refine", 0) / max(1, sum(labels.values())), 4),
    **result,
}
write_report("audit_retention_check.json", payload)
sys.exit(0 if payload["pass"] else 1)
