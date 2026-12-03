# -*- coding: utf-8 -*-
"""Validate authorization label from ordered segment-matching rules."""
from __future__ import annotations

import collections
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from semantics import authorization_eval
from validate_common import compare, load_records, write_report

rows = load_records()
result = compare(rows, "authorization")
labels = collections.Counter()
boundary = 0
for rec in rows:
    if rec["category"] != "authorization":
        continue
    payload = rec["state"].get("observation", {}).get("payload", {})
    if payload.get("boundary_example"):
        boundary += 1
    labels[rec["labels"][next(iter(rec["labels"]))]["value"]] += 1
payload = {
    "script": "validate_authorization.py",
    "version": "v3.9",
    "rule": "segment match; * one segment; deny overrides; expired inert; exact principal/action; no allow -> false",
    "labels": {str(k): v for k, v in labels.items()},
    "boundary_questions": boundary,
    **result,
}
write_report("authorization_check.json", payload)
sys.exit(0 if payload["pass"] else 1)
