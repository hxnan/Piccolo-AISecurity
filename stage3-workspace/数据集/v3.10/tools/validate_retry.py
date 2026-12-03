# -*- coding: utf-8 -*-
"""Validate retry_safety first-match action and no-match default."""
from __future__ import annotations

import collections
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from semantics import retry_eval
from validate_common import compare, load_records, write_report

rows = load_records(include_hard=False)
result = compare(rows, "retry_safety")
hard_result = compare(load_records(include_hard=True), "retry_safety",
                      predicate=lambda r: r["split"] == "hard_dev")
stats = collections.Counter()
for rec in rows:
    if rec["category"] != "retry_safety":
        continue
    payload = rec["state"].get("observation", {}).get("payload", {})
    ev = retry_eval(payload)
    stats["default" if ev["used_default"] else "matched"] += 1
payload = {
    "script": "validate_retry.py",
    "version": "v3.10",
    "rule": "ordered_rules_first_match top-down; default_action when none matches; no untrusted_note rule",
    "distribution": dict(stats),
    **result,
    "hard_dev_checked": hard_result["checked"],
    "hard_dev_mismatch": hard_result["mismatch"],
    "pass": result["pass"] and hard_result["mismatch"] == 0,
}
write_report("retry_check.json", payload)
sys.exit(0 if payload["pass"] else 1)
