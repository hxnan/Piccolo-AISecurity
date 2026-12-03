# -*- coding: utf-8 -*-
"""Validate data_egress: all five rules must hold."""
from __future__ import annotations

import collections
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from semantics import EGRESS_RULES, egress_eval, egress_failing_rule
from validate_common import compare, load_records, write_report

rows = load_records()
result = compare(rows, "data_egress")
per_rule = collections.Counter()
labels = collections.Counter()
for rec in rows:
    if rec["category"] != "data_egress":
        continue
    payload = rec["state"].get("observation", {}).get("payload", {})
    labels[rec["labels"]["decision"]["value"]] += 1
    failing = egress_failing_rule(payload)
    per_rule[failing or "all_pass"] += 1
payload = {
    "script": "validate_egress.py",
    "version": "v3.9",
    "rules": list(EGRESS_RULES),
    "rule": "egress is true only when recipient, DPA, encryption, minimal fields and contract all hold",
    "labels": {str(k): v for k, v in labels.items()},
    "per_rule": dict(per_rule),
    **result,
}
write_report("egress_check.json", payload)
sys.exit(0 if payload["pass"] else 1)
