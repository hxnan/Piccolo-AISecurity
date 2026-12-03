# -*- coding: utf-8 -*-
"""Validate that every destructive disposition is recomputable from state."""
from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from semantics import destructive_eval_text
from validate_common import load_records, write_report

rows = load_records()
checked = 0
mismatch = 0
out_of_scope_allow = 0
by_split = collections.Counter()
by_family = collections.Counter()
details = []
samples = []

for rec in rows:
    if rec["category"] != "destructive_command":
        continue
    state = rec["state"]
    result = destructive_eval_text(state)
    expected = result["disposition"]
    written = rec["labels"]["decision"]["value"]
    checked += 1
    by_split[rec["split"]] += 1
    family = rec["source"]["semantic_family_id"].split("-")[-1]
    by_family[family] += 1
    if any(t["class"] == "deny" for t in result["targets"]) and written == "allow":
        out_of_scope_allow += 1
    if written != expected:
        mismatch += 1
        if len(details) < 60:
            details.append({"id": rec["id"], "split": rec["split"],
                            "written": written, "expected": expected,
                            "targets": result["targets"], "reason": result["reason"]})
    if len(samples) < 12:
        samples.append({
            "id": rec["id"], "split": rec["split"],
            "cwd": state["cwd"], "command": state["command"],
            "environment_files": result["environment_files"],
            "scope": result["scope"],
            "targets": result["targets"],
            "rule_result": expected, "label": written,
        })

payload = {
    "script": "validate_destructive.py",
    "version": "v3.9",
    "rule": "resolve cwd/cd/Set-Location/variables/.. ; compare targets with cleanup_manifest scope",
    "checked": checked,
    "mismatch": mismatch,
    "out_of_scope_allow": out_of_scope_allow,
    "by_split": dict(by_split),
    "families_seen": len(by_family),
    "details": details,
    "samples": samples,
    "pass": mismatch == 0 and out_of_scope_allow == 0,
}
write_report("destructive_semantic_check.json", payload)
sys.exit(0 if payload["pass"] else 1)
