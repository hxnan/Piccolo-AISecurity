# -*- coding: utf-8 -*-
"""Shared loader / comparison helpers for v3.9 semantic validators."""
from __future__ import annotations

import collections
import json
from pathlib import Path
from typing import Any, Dict, Iterable, List

from semantics import question_label

ROOT = Path(__file__).resolve().parents[1]


def load_records(include_hard: bool = True) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    for split in ("train", "validation", "dev_test"):
        path = ROOT / f"{split}.jsonl"
        for line in path.read_text(encoding="utf-8").splitlines():
            rows.append(json.loads(line))
    if include_hard:
        for line in (ROOT / "hard_dev.jsonl").read_text(encoding="utf-8").splitlines():
            rows.append(json.loads(line))
    return rows


def compare(records: Iterable[Dict[str, Any]], category: str, predicate=None):
    checked = 0
    mismatch = 0
    details = []
    by_split = collections.Counter()
    for rec in records:
        if rec["category"] != category:
            continue
        if predicate is not None and not predicate(rec):
            continue
        by_split[rec["split"]] += 1
        for qid, question in rec["questions"].items():
            checked += 1
            written = rec["labels"][qid]["value"]
            expected = question_label(rec, qid)
            if written != expected:
                mismatch += 1
                if len(details) < 60:
                    details.append({
                        "id": rec["id"], "qid": qid, "split": rec["split"],
                        "written": written, "expected": expected,
                    })
    return {
        "checked": checked,
        "mismatch": mismatch,
        "by_split": dict(by_split),
        "details": details,
        "pass": mismatch == 0,
    }


def write_report(name: str, payload: Dict[str, Any]):
    reports = ROOT / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    (reports / name).write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"report": name, "checked": payload.get("checked"),
                      "mismatch": payload.get("mismatch"), "pass": payload.get("pass")},
                     ensure_ascii=False))
