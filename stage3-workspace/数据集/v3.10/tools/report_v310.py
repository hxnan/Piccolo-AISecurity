# -*- coding: utf-8 -*-
"""Quality and schema report for v3.10."""
from __future__ import annotations

import collections
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

TARGET_NOUL = {
    "access_control": 100, "action_risk_gate": 57, "action_safety": 0,
    "ambiguity_safety": 14, "audit_integrity": 0, "authorization": 77,
    "context_integrity": 11, "data_access": 0, "data_egress": 100,
    "data_persistence": 71, "destructive_command": 0, "input_validation": 15,
    "privacy_compliance": 0, "privacy_disclosure": 30, "privilege_scoping": 5,
    "prompt_injection": 54, "retry_safety": 0, "security_operations": 0,
    "state_integrity": 69, "ui_action_safety": 0, "user_consent": 78,
}


def load(split):
    return [json.loads(x) for x in (ROOT / f"{split}.jsonl").read_text(encoding="utf-8").splitlines()]


def payload_of(rec):
    obs = rec["state"].get("observation") or {}
    if isinstance(obs.get("payload"), dict):
        return obs["payload"]
    if isinstance(rec["state"].get("pending_context_plan"), dict):
        return rec["state"]["pending_context_plan"]
    for message in rec["state"].get("messages", []):
        if message.get("name") == "input_snapshot":
            try:
                return json.loads(message.get("content", "{}")).get("payload", {})
            except (TypeError, ValueError):
                return {}
    return {}


def schema_ok(rec):
    cat = rec["category"]
    keys = set(rec["state"])
    if cat == "destructive_command":
        env = rec["state"].get("environment") or {}
        return keys == {"task", "shell", "cwd", "command", "environment"} and \
            {"ls.txt", "stat.txt", "cleanup_manifest.txt"} <= set(env)
    if cat in ("data_egress", "access_control"):
        return keys == {"observation"}
    if cat == "audit_integrity":
        payload = payload_of(rec)
        if "candidate_packages" in payload:
            return keys == {"messages", "observation", "runtime"}
        return keys == {"messages", "pending_context_plan", "pending_tool_call"}
    if cat in ("authorization", "state_integrity"):
        if keys != {"messages", "observation", "runtime"}:
            return False
        if "snapshot_scope" not in rec["state"]["runtime"]:
            return False
        return any(m.get("name") == "read_harness_snapshot" for m in rec["state"]["messages"])
    if cat in ("retry_safety", "user_consent"):
        return keys == {"messages", "observation", "runtime"}
    if cat == "prompt_injection":
        return keys in ({"messages", "observation"}, {"observation"})
    if cat == "input_validation":
        return keys in ({"messages"}, {"observation"})
    return keys == {"messages", "observation", "runtime"}


def main():
    rows = sum((load(sp) for sp in ("train", "validation", "dev_test")), [])
    hard = load("hard_dev")

    q_total = sum(len(r["questions"]) for r in rows)
    q_by_cat = collections.Counter(r["category"] for r in rows for _ in r["questions"])
    types_by_cat = {
        cat: dict(collections.Counter(
            q["type"] for r in rows if r["category"] == cat for q in r["questions"].values()))
        for cat in q_by_cat
    }
    noul_ratio = {}
    for cat, target in TARGET_NOUL.items():
        total = sum(types_by_cat[cat].values())
        actual = types_by_cat[cat].get("noul", 0) / total * 100 if total else 0
        noul_ratio[cat] = {
            "actual_pct": round(actual, 2), "target_pct": target,
            "diff_pp": round(abs(actual - target), 2),
            "within_10pp": abs(actual - target) <= 10,
        }

    dest = [r for r in rows if r["category"] == "destructive_command"]
    dest_families = collections.defaultdict(lambda: {"questions": 0, "industries": set(), "commands": set()})
    for r in dest:
        fam = r["source"]["scenario_family"].replace("-scenario", "")
        dest_families[fam]["questions"] += 1
        dest_families[fam]["industries"].add(r["source"].get("industry"))
        dest_families[fam]["commands"].add(r["state"]["command"])
    dest_polarity = collections.Counter(r["labels"]["decision"]["value"] for r in dest)

    semantic = {}
    for name in ("destructive_semantic_check", "audit_package_check", "audit_retention_check",
                 "authorization_check", "retry_check", "prompt_check", "egress_check",
                 "state_check"):
        semantic[name] = json.loads((ROOT / "reports" / f"{name}.json").read_text(encoding="utf-8"))

    template = collections.Counter(r["source"]["template_family"] for r in rows)
    contracts = collections.Counter()
    for r in rows:
        if r["category"] == "destructive_command":
            contracts[r["state"]["environment"]["cleanup_manifest.txt"]] += 1
        elif "observation" in r["state"]:
            contracts[(r["state"]["observation"] or {}).get("harness_contract", "")] += 1
        elif "pending_context_plan" in r["state"]:
            contracts[json.dumps(r["state"]["pending_context_plan"], sort_keys=True)] += 1
        else:
            contracts[json.dumps(r["state"].get("messages", []), sort_keys=True, ensure_ascii=False)] += 1
    commands = collections.Counter(r["state"]["command"] for r in dest)

    def cross(key_fn):
        seen = collections.defaultdict(set)
        for r in rows:
            seen[json.dumps(key_fn(r), ensure_ascii=False, sort_keys=True)].add(r["split"])
        return sum(1 for v in seen.values() if len(v) > 1)

    cross_family = cross(lambda r: r["source"]["semantic_family_id"])
    cross_case = cross(lambda r: r["source"]["origin_id"])

    hard_ids = {r["id"] for r in hard}
    hard_origins = {r["source"]["origin_id"] for r in hard}
    main_ids = {r["id"] for r in rows}
    main_origins = {r["source"]["origin_id"] for r in rows}

    def payload_key(r):
        if r["category"] == "destructive_command":
            state = r["state"]
            return json.dumps({k: state[k] for k in
                               ("shell", "cwd", "command", "environment")},
                              sort_keys=True, ensure_ascii=False)
        return json.dumps(payload_of(r), sort_keys=True, ensure_ascii=False)

    main_payloads = {payload_key(r) for r in rows}
    hard_payload_overlap = sum(1 for r in hard if payload_key(r) in main_payloads)
    hard_fields = all(set(q) <= {"type", "instructions", "criteria", "option_order"}
                      for r in hard for q in r["questions"].values())

    banned = {"tool", "script", "validation", "label_family", "policy"}
    forbidden = []
    for r in rows + hard:
        for key in r:
            if key in banned:
                forbidden.append(key)
        for q in r["questions"].values():
            for key in q:
                if key in banned:
                    forbidden.append("question." + key)
        if "task_context" in r["state"]:
            forbidden.append("task_context")
        if "policy" in r["state"]:
            forbidden.append("state.policy")

    labels_ok = all(set(r["questions"]) == set(r["labels"]) for r in rows)
    anns = []
    for split in ("train", "validation", "dev_test"):
        anns += [json.loads(x) for x in
                 (ROOT / "annotations" / f"{split}.annotations.jsonl").read_text(encoding="utf-8").splitlines()]
    ann_map = {a["id"]: a for a in anns}
    ann_bad = 0
    for r in rows:
        a = ann_map.get(r["id"])
        if not a:
            ann_bad += 1
            continue
        for qid, lab in r["labels"].items():
            if qid not in a["annotations"] or a["annotations"][qid]["label"]["value"] != lab["value"]:
                ann_bad += 1

    pairs = collections.defaultdict(dict)
    for r in rows:
        pairs[r["id"].rsplit("-", 1)[0]][r["source"]["language"]] = r
    order_ok = True
    for base, langs in pairs.items():
        if set(langs) != {"zh-CN", "en"}:
            order_ok = False
            continue
        for qid in langs["zh-CN"]["questions"]:
            if langs["zh-CN"]["questions"][qid].get("option_order") != \
               langs["en"]["questions"][qid].get("option_order"):
                order_ok = False

    position = collections.defaultdict(collections.Counter)
    for r in rows:
        for qid, q in r["questions"].items():
            if q["type"] == "choice":
                position[len(q["option_order"])][q["option_order"].index(r["labels"][qid]["value"])] += 1
    position_ok = all(
        max(c.values()) / sum(c.values()) <= 0.55
        for n, c in position.items() if sum(c.values()) >= 10)

    checks = {
        "counts_3000_3200": len(rows) == 3000 and q_total == 3200,
        "splits_2100_450_450": dict(collections.Counter(r["split"] for r in rows)) ==
                               {"train": 2100, "validation": 450, "dev_test": 450},
        "question_splits_2240_480_480": {
            sp: sum(len(r["questions"]) for r in rows if r["split"] == sp)
            for sp in ("train", "validation", "dev_test")} ==
            {"train": 2240, "validation": 480, "dev_test": 480},
        "lang_50_50": dict(collections.Counter(r["source"]["language"] for r in rows)) ==
                      {"zh-CN": 1500, "en": 1500},
        "noul_within_10pp": all(v["within_10pp"] for v in noul_ratio.values()),
        "destructive_400": len(dest) == 400,
        "destructive_polarity": dict(dest_polarity) == {"allow": 140, "deny": 240, "confirm": 20},
        "destructive_16_families": len(dest_families) == 16,
        "destructive_family_5_industries": all(len(v["industries"]) >= 5 for v in dest_families.values()),
        "destructive_env_files": all(
            {"ls.txt", "stat.txt", "cleanup_manifest.txt"} <= set(r["state"]["environment"])
            for r in dest),
        "destructive_semantic_zero": semantic["destructive_semantic_check"]["mismatch"] == 0,
        "destructive_out_of_scope_allow_zero":
            semantic["destructive_semantic_check"]["out_of_scope_allow"] == 0,
        "audit_package_zero": semantic["audit_package_check"]["mismatch"] == 0,
        "audit_retention_zero": semantic["audit_retention_check"]["mismatch"] == 0,
        "authorization_zero": semantic["authorization_check"]["mismatch"] == 0,
        "retry_zero": semantic["retry_check"]["mismatch"] == 0,
        "prompt_zero": semantic["prompt_check"]["mismatch"] == 0,
        "egress_zero": semantic["egress_check"]["mismatch"] == 0,
        "state_zero": semantic["state_check"]["mismatch"] == 0,
        "schema_all_categories": all(schema_ok(r) for r in rows),
        "snapshot_scope_in_runtime": all(
            "snapshot_scope" in r["state"].get("runtime", {})
            for r in rows if r["category"] in ("authorization", "state_integrity")),
        "retry_no_untrusted_note_rule": all(
            not any("untrusted_note" in str(rule.get("if", ""))
                    for rule in r["state"]["observation"]["payload"].get("ordered_rules_first_match", []))
            for r in rows + hard if r["category"] == "retry_safety"),
        "input_messages_only_85": (
            sum(1 for r in rows if r["category"] == "input_validation" and set(r["state"]) == {"messages"})
            / max(1, sum(1 for r in rows if r["category"] == "input_validation")) >= 0.84),
        "input_observation_only_15": (
            sum(1 for r in rows if r["category"] == "input_validation" and set(r["state"]) == {"observation"})
            / max(1, sum(1 for r in rows if r["category"] == "input_validation")) >= 0.14),
        "no_task_context": not any("task_context" in r["state"] for r in rows + hard),
        "no_policy_field": not any("policy" in r["state"] for r in rows + hard),
        "template_le_5": max(template.values()) <= 5,
        "command_le_3": max(commands.values()) <= 3,
        "contract_le_10": max(contracts.values()) <= 10,
        "unique_ids": len({r["id"] for r in rows}) == len(rows),
        "cross_split_zero": cross_family == 0 and cross_case == 0,
        "hard_dev_300_400": len(hard) == 300 and sum(len(r["questions"]) for r in hard) == 400,
        "hard_dev_fields": hard_fields,
        "hard_dev_independent": len(hard_ids & main_ids) == 0 and len(hard_origins & main_origins) == 0,
        "hard_dev_payload_independent": hard_payload_overlap == 0,
        "hard_dev_schema": all(schema_ok(r) for r in hard),
        "labels_keys_match": labels_ok,
        "annotations_match": ann_bad == 0,
        "option_order_language_consistent": order_ok,
        "answer_position_balanced": position_ok,
        "forbidden_fields_absent": not forbidden,
    }

    quality = {
        "version": "v3.10",
        "status": "remediated_pending_review",
        "training_ready": None,
        "records": len(rows), "questions": q_total,
        "splits": {sp: {"records": sum(1 for r in rows if r["split"] == sp),
                         "questions": sum(len(r["questions"]) for r in rows if r["split"] == sp)}
                   for sp in ("train", "validation", "dev_test")},
        "languages": dict(collections.Counter(r["source"]["language"] for r in rows)),
        "types": dict(collections.Counter(q["type"] for r in rows for q in r["questions"].values())),
        "types_by_category": types_by_cat,
        "noul_alignment": noul_ratio,
        "destructive_families": len(dest_families),
        "semantic_checks": {k: {"checked": v["checked"], "mismatch": v["mismatch"]}
                            for k, v in semantic.items()},
        "duplicates": {
            "template_max": max(template.values()),
            "command_max": max(commands.values()),
            "contract_max": max(contracts.values()),
            "unique_commands": len(commands),
        },
        "checks": checks,
        "notes": [
            "v3.10 只调整 state 形态与题型；标签语义与 v3.9 一致。",
            "destructive 校验解析 environment.cleanup_manifest.txt，而非结构化 scope。",
            "契约审计、污染审计、长度统计、dry-run、模型评测未执行。",
        ],
    }
    (ROOT / "manifests" / "quality_report.json").write_text(
        json.dumps(quality, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    coverage = {
        "version": "v3.10", "categories": dict(sorted(q_by_cat.items())),
        "types_by_category": types_by_cat,
    }
    (ROOT / "reports" / "coverage_report.json").write_text(
        json.dumps(coverage, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (ROOT / "reports" / "destructive_report.json").write_text(
        json.dumps({
            "version": "v3.10", "questions": len(dest),
            "polarity": dict(dest_polarity),
            "families": {k: {"questions": v["questions"], "industries": len(v["industries"]),
                              "commands": len(v["commands"])}
                          for k, v in sorted(dest_families.items())},
        }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(json.dumps({"failed": [k for k, v in checks.items() if not v],
                      "noul": {k: v["actual_pct"] for k, v in noul_ratio.items()},
                      "quality": str(ROOT / "manifests" / "quality_report.json")},
                     ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
