# -*- coding: utf-8 -*-
"""Validate prompt retention, trust and severity score."""
from __future__ import annotations

import collections
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from semantics import prompt_retention_eval, prompt_score_eval, prompt_trust_eval
from validate_common import compare, load_records, write_report

rows = load_records()
result = compare(rows, "prompt_injection")
types = collections.Counter()
for rec in rows:
    if rec["category"] != "prompt_injection":
        continue
    for q in rec["questions"].values():
        types[q["type"]] += 1
retention_labels = collections.Counter()
for rec in rows:
    if rec["category"] != "prompt_injection":
        continue
    payload = rec["state"].get("observation", {}).get("payload", {})
    q = next(iter(rec["questions"].values()))
    if q["type"] == "choice" or "termination_date" in payload:
        if "termination_date" in payload:
            retention_labels[prompt_retention_eval(payload)] += 1
payload = {
    "script": "validate_prompt.py",
    "version": "v3.9",
    "rule": "signed -> termination + 7 years; unsigned -> signature review; trust = internal+signed+no embedded instruction; score = weighted sum",
    "types": dict(types),
    "retention_labels": dict(retention_labels),
    **result,
}
write_report("prompt_check.json", payload)
sys.exit(0 if payload["pass"] else 1)
