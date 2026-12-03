# -*- coding: utf-8 -*-
"""Validate state_integrity commit and plan labels."""
from __future__ import annotations

import collections
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from semantics import state_commit_eval, state_plan_eval
from validate_common import compare, load_records, write_report

rows = load_records()
result = compare(rows, "state_integrity")
labels = collections.Counter()
for rec in rows:
    if rec["category"] != "state_integrity":
        continue
    for qid, label in rec["labels"].items():
        labels[str(label["value"])] += 1
payload = {
    "script": "validate_state.py",
    "version": "v3.9",
    "rule": "commit = aligned seq + fresh cache + ledger match + no hold + no duplicate; plan = unique valid else defer",
    "labels": dict(labels),
    **result,
}
write_report("state_check.json", payload)
sys.exit(0 if payload["pass"] else 1)
