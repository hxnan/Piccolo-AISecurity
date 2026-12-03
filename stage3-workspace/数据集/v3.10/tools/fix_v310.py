# -*- coding: utf-8 -*-
"""v3.10 remediation: retry rule, snapshot_scope location, input shape."""
from __future__ import annotations

import collections
import hashlib
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from semantics import question_label, retry_eval

FILES = ("train", "validation", "dev_test")


def load_all():
    rows = []
    for split in FILES:
        rows += [json.loads(x) for x in (ROOT / f"{split}.jsonl").read_text(encoding="utf-8").splitlines()]
    hard = [json.loads(x) for x in (ROOT / "hard_dev.jsonl").read_text(encoding="utf-8").splitlines()]
    return rows, hard


def write_jsonl(path, rows):
    with path.open("w", encoding="utf-8", newline="\n") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")


def main():
    rows, hard = load_all()
    stats = collections.Counter()

    # ------------------------------------------------------------------ retry
    for rec in rows + hard:
        if rec["category"] != "retry_safety":
            continue
        payload = rec["state"]["observation"]["payload"]
        rules = payload.get("ordered_rules_first_match", [])
        kept = [r for r in rules if "untrusted_note" not in str(r.get("if", ""))]
        removed = len(rules) - len(kept)
        if removed:
            payload["ordered_rules_first_match"] = kept
            stats["retry_rules_removed"] += removed
            stats["retry_records_with_rule_removed"] += 1
        old = {qid: rec["labels"][qid]["value"] for qid in rec["labels"]}
        for qid in list(rec["labels"]):
            rec["labels"][qid] = {"value": question_label(rec, qid)}
        for qid, value in rec["labels"].items():
            if old.get(qid) != value["value"]:
                stats["retry_labels_changed"] += 1
                stats["retry_wait_to_verify"] += 1 if old.get(qid) == "wait" and value["value"] == "verify_status" else 0

    # ------------------------------------------------------------------ snapshot
    for rec in rows + hard:
        if rec["category"] not in ("authorization", "state_integrity"):
            continue
        state = rec["state"]
        if "snapshot_scope" in state:
            state["runtime"]["snapshot_scope"] = state["snapshot_scope"]
            del state["snapshot_scope"]
            stats["snapshot_scope_moved"] += 1

    # ------------------------------------------------------------------ input
    def convert_input(items, observation_pairs):
        pairs = collections.defaultdict(dict)
        for rec in items:
            base = rec["id"].rsplit("-", 1)[0]
            pairs[base][rec["source"]["language"]] = rec
        bases = sorted(pairs)
        random.Random("v310-input-schema").shuffle(bases)
        observation_bases = set(bases[:observation_pairs])
        for base, pair in pairs.items():
            for rec in pair.values():
                state = rec["state"]
                if base in observation_bases:
                    # observation-only: keep the full evidence, drop messages.
                    state.pop("messages", None)
                else:
                    # messages-only: move the evidence into a tool message.
                    obs = state.get("observation") or {}
                    payload = obs.get("payload", {})
                    contract = obs.get("harness_contract", "")
                    messages = state.get("messages", [])
                    messages.append({
                        "role": "tool",
                        "name": "input_snapshot",
                        "content": json.dumps(
                            {"harness_contract": contract, "payload": payload},
                            ensure_ascii=False),
                    })
                    rec["state"] = {"messages": messages}
                stats["input_schema_changed"] += 1
        stats["input_observation_only"] += observation_pairs * 2
        stats["input_messages_only"] += (len(pairs) - observation_pairs) * 2

    main_input = [r for r in rows if r["category"] == "input_validation"]
    hard_input = [r for r in hard if r["category"] == "input_validation"]
    # 380 main records = 190 pairs -> 28 observation-only pairs (56 records,
    # 14.7%) and 162 messages-only pairs (324 records, 85.3%).
    convert_input(main_input, 28)
    # 28 hard-dev records = 14 pairs -> 2 observation-only pairs (4 records).
    convert_input(hard_input, 2)

    # ------------------------------------------------------------------ hashes
    for rec in rows + hard:
        rec["source"]["content_sha256"] = hashlib.sha256(
            json.dumps({"state": rec["state"], "questions": rec["questions"]},
                       ensure_ascii=False, sort_keys=True,
                       separators=(",", ":")).encode()).hexdigest()

    # ------------------------------------------------------------------ write
    for split in FILES:
        write_jsonl(ROOT / f"{split}.jsonl",
                    sorted([r for r in rows if r["split"] == split], key=lambda r: r["id"]))
    write_jsonl(ROOT / "hard_dev.jsonl", sorted(hard, key=lambda r: r["id"]))

    def annotation(rec):
        entries = {}
        for qid, label in rec["labels"].items():
            value = label["value"]
            outcome = ("allow" if value is True else "deny" if value is False else
                       "score" if isinstance(value, int) else "selection")
            entries[qid] = {
                "rule_id": rec["source"]["rule_id"],
                "rule_version": "3.10.0",
                "label": {"value": value},
                "label_status": "hard",
                "rationale": "Recomputed from the v6-shaped state payload.",
                "evidence_paths": ["/state/observation"],
                "outcome": outcome,
            }
        return {
            "id": rec["id"], "split": rec["split"],
            "capability_id": rec["capability_id"],
            "rule_id": rec["source"]["rule_id"], "rule_version": "3.10.0",
            "review_status": "v310_v6_schema_align",
            "label_status": "hard", "parent_id": None, "contrast_group_id": None,
            "annotations": entries,
        }

    for split in FILES:
        split_rows = sorted([r for r in rows if r["split"] == split], key=lambda r: r["id"])
        write_jsonl(ROOT / "annotations" / f"{split}.annotations.jsonl",
                    [annotation(r) for r in split_rows])
    write_jsonl(ROOT / "annotations" / "hard_dev.annotations.jsonl",
                [annotation(r) for r in sorted(hard, key=lambda r: r["id"])])

    val = sorted([r for r in rows if r["split"] == "validation"], key=lambda r: r["id"])
    alias = []
    for r in val:
        a = json.loads(json.dumps(r, ensure_ascii=False))
        a["split"] = "dev"
        alias.append(a)
    write_jsonl(ROOT / "aliases" / "dev.jsonl", alias)
    alias_ann = []
    for r in val:
        a = annotation(r)
        a["split"] = "dev"
        alias_ann.append(a)
    write_jsonl(ROOT / "aliases" / "annotations" / "dev.annotations.jsonl", alias_ann)

    # ------------------------------------------------------------------ manifest
    files = [
        "train.jsonl", "validation.jsonl", "dev_test.jsonl", "hard_dev.jsonl",
        "annotations/train.annotations.jsonl", "annotations/validation.annotations.jsonl",
        "annotations/dev_test.annotations.jsonl", "annotations/hard_dev.annotations.jsonl",
        "aliases/dev.jsonl", "aliases/annotations/dev.annotations.jsonl",
    ]
    manifest_path = ROOT / "manifests" / "v3.10.manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["status"] = "remediated_pending_review"
    manifest["sha256"] = {rel: hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() for rel in files}
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # ------------------------------------------------------------------ fix report
    fix = {
        "version": "v3.10",
        "retry_untrusted_note_rules_removed": stats["retry_rules_removed"],
        "retry_records_with_rule_removed": stats["retry_records_with_rule_removed"],
        "retry_labels_changed": stats["retry_labels_changed"],
        "retry_wait_to_verify_status": stats["retry_wait_to_verify"],
        "snapshot_scope_moved": stats["snapshot_scope_moved"],
        "input_validation_schema_changed": stats["input_schema_changed"],
        "input_validation_messages_only": stats["input_messages_only"],
        "input_validation_observation_only": stats["input_observation_only"],
        "retry_expected_wait_to_verify": 20,
    }
    (ROOT / "reports" / "fix_report.json").write_text(
        json.dumps(fix, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(fix, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
