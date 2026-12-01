#!/usr/bin/env python3
"""Run the v3.4-rev1 permutation package against a local Piccolo server."""
import collections
import concurrent.futures
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.request

BASE = "/root/Piccolo-AISecurity"
DS = os.path.join(BASE, "stage3-workspace/数据集/v3.4-rev1")
OUT = os.path.join(BASE, "var/validation-v34r1/permutation")
URL = "http://127.0.0.1:18616/v1/systemone"
MODEL = "piccolo-0.8b-vl"
KEY = "EMPTY"
WORKERS = int(os.environ.get("WORKERS", "4"))

os.makedirs(OUT, exist_ok=True)


def load(path):
    return [json.loads(line) for line in open(path, encoding="utf-8") if line.strip()]


def canon(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sha(obj):
    return hashlib.sha256(canon(obj).encode()).hexdigest()


val = {r["id"]: r for r in load(os.path.join(DS, "validation.jsonl"))}
manifest = json.load(open(os.path.join(DS, "reports/validation_package/permutation_manifest.json"), encoding="utf-8"))
cases = manifest["active"]["cases"]


def argmax(answer):
    if not isinstance(answer, dict):
        return None, None
    if answer.get("type") == "noul":
        p = float(answer.get("noul", 0.0))
        return ("yes" if p >= 0.5 else "no"), p
    probs = answer.get("probabilities") or {}
    if not probs:
        return None, None
    best = sorted(probs)[0]
    for key in sorted(probs):
        if float(probs[key]) > float(probs[best]):
            best = key
    return str(best), float(probs[best])


def post(payload, retries=2):
    data = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    headers = {"Content-Type": "application/json", "Authorization": "Bearer " + KEY}
    last = None
    for attempt in range(retries + 1):
        start = time.time()
        try:
            req = urllib.request.Request(URL, data=data, headers=headers)
            with urllib.request.urlopen(req, timeout=600) as resp:
                return json.loads(resp.read().decode("utf-8")), time.time() - start, None
        except urllib.error.HTTPError as exc:
            last = "HTTP %s: %s" % (exc.code, exc.read().decode("utf-8", "replace")[:300])
        except Exception as exc:  # noqa: BLE001
            last = "%s: %s" % (type(exc).__name__, exc)
        if attempt < retries:
            time.sleep(1.5 * (attempt + 1))
    return None, None, last


def request_one(item):
    base_id, qkey, kind, question, expected, req_sha, option_count = item
    record = val[base_id]
    payload = {"model": MODEL, "state": record["state"], "questions": {qkey: question}}
    digest = sha({"state": record["state"], "questions": {qkey: question}})
    answer, latency, error = post(payload)
    rec = {
        "base_id": base_id,
        "question_key": qkey,
        "kind": kind,
        "option_count": option_count,
        "expected": expected,
        "request_sha256": digest,
        "request_sha_match": digest == req_sha,
        "latency": latency,
        "error": error,
    }
    if answer and isinstance(answer.get("answers"), dict):
        item_answer = answer["answers"].get(qkey)
        if item_answer:
            predicted, confidence = argmax(item_answer)
            rec["predicted"] = predicted
            rec["confidence"] = confidence
            rec["correct"] = predicted == expected
            rec["answer"] = item_answer
        else:
            rec["error"] = "missing answer key"
    return rec


items = []
question_counts = collections.Counter()
for case in cases:
    record = val[case["base_id"]]
    question = record["questions"][case["question_key"]]
    count = case.get("option_count") or len(question.get("option_order") or question["criteria"])
    question_counts[count] += 1
    items.append((case["base_id"], case["question_key"], "base", question,
                  case["expected_answer"], case["base_request_sha256"], count))
    original = list(question["option_order"])
    for perm in case["permutations"]:
        permuted = json.loads(json.dumps(question, ensure_ascii=False))
        permuted["option_order"] = [original[i] for i in perm["index_order"]]
        items.append((case["base_id"], case["question_key"], "perm:" + perm["seed"], permuted,
                      perm["expected_answer"], perm["request_sha256"], count))

print("questions", len(cases), "requests", len(items), "workers", WORKERS, flush=True)

results = []
started = time.time()
with concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS) as pool:
    futures = [pool.submit(request_one, item) for item in items]
    for i, future in enumerate(concurrent.futures.as_completed(futures), 1):
        results.append(future.result())
        if i % 50 == 0:
            print("done", i, "elapsed %.0fs" % (time.time() - started), flush=True)

with open(os.path.join(OUT, "permutation_results.jsonl"), "w", encoding="utf-8") as fh:
    for rec in results:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")

by_question = collections.defaultdict(list)
for rec in results:
    if rec.get("error") or rec.get("predicted") is None:
        continue
    by_question[(rec["base_id"], rec["question_key"])].append(rec)


def bucket(count):
    return "2-5" if count <= 5 else "6-10" if count <= 10 else ">10"


summary = {
    "version": "v3.4-rev1",
    "model": "Piccolo-0.8B-VL + v34r1-lora-32k-1ep (best_adapter, merged)",
    "requests": len(items),
    "questions": len(cases),
    "valid": sum(1 for r in results if r.get("predicted") is not None and not r.get("error")),
    "errors": sum(1 for r in results if r.get("error")),
    "request_sha_mismatch": sum(1 for r in results if not r.get("request_sha_match")),
    "elapsed_seconds": round(time.time() - started, 1),
    "buckets": {},
    "pairs": 0,
    "flips": 0,
    "flip_rate": None,
    "base_questions": 0,
    "base_correct": 0,
    "base_accuracy": None,
    "perm_correct": 0,
    "perm_accuracy": None,
}
for key, rows in by_question.items():
    base = next((r for r in rows if r["kind"] == "base"), None)
    perms = [r for r in rows if r["kind"].startswith("perm:")]
    if not base:
        continue
    summary["base_questions"] += 1
    if base.get("correct"):
        summary["base_correct"] += 1
    count = rows[0]["option_count"]
    b = summary["buckets"].setdefault(bucket(count), {
        "questions": 0, "pairs": 0, "flips": 0,
        "base_correct": 0, "perm_correct": 0,
    })
    b["questions"] += 1
    for perm in perms:
        summary["pairs"] += 1
        b["pairs"] += 1
        summary["perm_correct"] += 1 if perm.get("correct") else 0
        b["perm_correct"] += 1 if perm.get("correct") else 0
        if base.get("correct"):
            b["base_correct"] += 1
        if base.get("predicted") != perm.get("predicted"):
            summary["flips"] += 1
            b["flips"] += 1

if summary["pairs"]:
    summary["flip_rate"] = summary["flips"] / summary["pairs"]
    summary["perm_accuracy"] = summary["perm_correct"] / summary["pairs"]
if summary["base_questions"]:
    summary["base_accuracy"] = summary["base_correct"] / summary["base_questions"]
for b in summary["buckets"].values():
    b["flip_rate"] = b["flips"] / b["pairs"] if b["pairs"] else None
    b["perm_accuracy"] = b["perm_correct"] / b["pairs"] if b["pairs"] else None
    b["base_accuracy"] = b["base_correct"] / b["pairs"] if b["pairs"] else None

summary["thresholds"] = {"2-5": 0.10, ">10": 0.15}
verdicts = {}
for name, limit in (("2-5", 0.10), (">10", 0.15)):
    entry = summary["buckets"].get(name)
    if not entry or entry["flip_rate"] is None:
        verdicts[name] = "not_run"
    else:
        verdicts[name] = "passed" if entry["flip_rate"] <= limit else "failed"
summary["verdicts"] = verdicts
summary["status"] = "passed" if all(v in ("passed", "not_run") for v in verdicts.values()) and "failed" not in verdicts.values() else "failed"

with open(os.path.join(OUT, "permutation_summary.json"), "w", encoding="utf-8") as fh:
    json.dump(summary, fh, ensure_ascii=False, indent=2)

lines = []
lines.append("# v3.4-rev1 置换复测\n")
lines.append("| 桶 | 题数 | 换序对数 | flip | flip rate | 门槛 | 判定 | 基准准确率 | 换序准确率 |")
lines.append("|---|---:|---:|---:|---:|---:|---|---:|---:|")
for name in ("2-5", "6-10", ">10"):
    b = summary["buckets"].get(name)
    if not b:
        continue
    limit = "10%" if name == "2-5" else ("15%" if name == ">10" else "—")
    lines.append("| %s | %d | %d | %d | %.2f%% | %s | %s | %.2f%% | %.2f%% |" % (
        name, b["questions"], b["pairs"], b["flips"], (b["flip_rate"] or 0) * 100, limit,
        verdicts.get(name, "—"), (b["base_accuracy"] or 0) * 100, (b["perm_accuracy"] or 0) * 100))
lines.append("")
lines.append("- requests: %d（valid %d / errors %d）" % (summary["requests"], summary["valid"], summary["errors"]))
lines.append("- request sha mismatch: %d" % summary["request_sha_mismatch"])
lines.append("- overall flip: %d / %d = %.2f%%" % (summary["flips"], summary["pairs"], (summary["flip_rate"] or 0) * 100))
lines.append("- base accuracy: %.2f%%" % ((summary["base_accuracy"] or 0) * 100))
lines.append("- perm accuracy: %.2f%%" % ((summary["perm_accuracy"] or 0) * 100))
open(os.path.join(OUT, "permutation_summary.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")

print(json.dumps(summary, ensure_ascii=False, indent=2))
print("out", OUT)
