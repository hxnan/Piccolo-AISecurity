"""Input validation for independent AISecurity datasets."""

import hashlib
import json
import os
import stat
from pathlib import Path

GOLDEN_NAME = "ais_security_v5.jsonl"
GOLDEN_SHA256 = "b39d187b3444e9f6563f4ffdf07bce43345c8271eef8d26a8aae1e80aeb443cc"
EVALUATION_NAME = "ais_security_v6.jsonl"
EVALUATION_SHA256 = "debeb8c2284b3cc6a370912e0d73ca2e2290e59953bab4266dedd16241bd29d6"
SEED_SHA256 = "f75251cf82e8a8b3797fceba3ec4ce376922369bfdb7a9adcb010efc9129ae9f"
EVALUATION_MANIFEST_SHA256 = "9d1b39605a5cdfcd6282411d4dd546a86e841d335d0aa9efcab2bfb1caaa1ad1"
SPLITS = ("train", "validation", "dev_test")


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def invalid_constant(value):
    raise ValueError(f"invalid JSON constant: {value}")


def parse_json(text):
    return json.loads(text, object_pairs_hook=unique_object, parse_constant=invalid_constant)


def parse_jsonl(data):
    return [parse_json(line) for line in data.decode("utf-8").split("\n") if line.strip()]


def regular_path(path):
    """Reject symlinks, junctions, mounted directories and hard-linked files."""
    path = Path(path).absolute()
    if ".." in path.parts:
        raise ValueError("relative path traversal is forbidden")
    for item in (*reversed(path.parents), path):
        info = item.lstat()
        if stat.S_ISLNK(info.st_mode) or (
            getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
        ) or (os.name != "nt" and item.parent != item and item.is_mount()):
            raise ValueError("linked or mounted input path")
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError("input must be a regular file with one link")
    return path


def read_golden(path):
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError("golden v5 file is missing")
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != GOLDEN_SHA256:
        raise ValueError("golden v5 SHA-256 mismatch")
    return data


def require_independent_path(path):
    path = Path(path)
    forbidden = {
        ".git", "evaluation", GOLDEN_NAME, "ais_security_v5.manifest.json",
        "ais_security_v5_zh.jsonl", "ais_security_v5_zh.manifest.json", EVALUATION_NAME,
        "ais_security_v6.manifest.json", "aisecurity-v6-bootstrap", "seed_cases.jsonl",
        "retired-stage3-20261128",
    }
    resolved = [part.casefold() for part in path.resolve().parts]
    scoped_paths = {("var", "eval"), ("security", "training"), ("security", "results")}
    if (forbidden.intersection(resolved) or scoped_paths.intersection(zip(resolved, resolved[1:]))
            or any(part.startswith("piccolo-aisecurity-history-archive") for part in resolved)):
        raise ValueError("restricted AISecurity input path")
    return regular_path(path)


def read_independent(path):
    data = require_independent_path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() in {GOLDEN_SHA256, EVALUATION_SHA256, SEED_SHA256}:
        raise ValueError("frozen AISecurity evaluation or reference data is not an independent split")
    return data


def fingerprint(value):
    canonical = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode()).hexdigest()


def read_evaluation(path, *, frozen_v6=False):
    path = Path(path)
    if frozen_v6 or path.name.casefold() == EVALUATION_NAME:
        data = regular_path(path).read_bytes()
        if hashlib.sha256(data).hexdigest() != EVALUATION_SHA256:
            raise ValueError("frozen v6 SHA-256 mismatch")
        return data, parse_jsonl(data), True

    data = read_independent(path)
    rows = parse_jsonl(data)
    if (not rows or len({row["id"] for row in rows}) != len(rows)
            or {row.get("split") for row in rows} not in ({"validation"}, {"dev_test"})):
        raise ValueError("independent evaluation expects one validation or dev_test split with unique IDs")

    manifest = Path(__file__).with_name("ais_security_v6.manifest.json").read_bytes()
    if hashlib.sha256(manifest).hexdigest() != EVALUATION_MANIFEST_SHA256:
        raise ValueError("v6 seed exclusion manifest SHA-256 mismatch")
    exclusions = parse_json(manifest.decode())["excluded_seed_fingerprints"]
    seed_ids = set(exclusions["record_id"])
    seed_requests = set(exclusions["model_request"])
    legacy_sources = {"HarnessJevBench", "JevBench", "self-extended"}
    for row in rows:
        source = row.get("source")
        if not isinstance(source, dict):
            raise ValueError("independent evaluation requires source metadata")
        request = {key: row[key] for key in ("state", "questions")}
        if (source.get("benchmark") in legacy_sources
                or fingerprint(row["id"]) in seed_ids or fingerprint(request) in seed_requests):
            raise ValueError("v5-derived or seed records cannot enter current evaluation")
    return data, rows, False


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def check_state(value):
    if isinstance(value, dict):
        forbidden = {"gold", "answers", "expected", "labels", "origin_id", "template_family",
                     "source_version", "rule_version", "adjudication"}
        if any(key.casefold() in forbidden for key in value):
            raise ValueError("supervision or provenance field in model state")
        for child in value.values():
            check_state(child)
    elif isinstance(value, list):
        for child in value:
            check_state(child)


def question_keys(question):
    if not isinstance(question, dict) or set(question) - {"type", "instructions", "criteria", "option_order"}:
        raise ValueError("unexpected field in model question")
    if not nonempty(question.get("instructions")):
        raise ValueError("question instructions must be nonempty")
    kind, criteria = question.get("type"), question.get("criteria")
    if kind == "choice":
        order = question.get("option_order")
        if (not isinstance(criteria, dict) or not 2 <= len(criteria) <= 255
                or not all(nonempty(k) and nonempty(v) for k, v in criteria.items())
                or not isinstance(order, list) or not all(nonempty(k) for k in order)
                or len(order) != len(criteria) or set(order) != set(criteria)):
            raise ValueError("invalid criteria or option_order for choice")
        return tuple(order)
    if "option_order" in question:
        raise ValueError("option_order is only allowed for choice")
    if kind == "noul":
        if "criteria" in question and (not isinstance(criteria, dict)
                or set(criteria) != {"false", "true"} or not all(map(nonempty, criteria.values()))):
            raise ValueError("invalid noul criteria")
        return (False, True)
    if kind == "score" and isinstance(criteria, list) and 2 <= len(criteria) <= 255:
        if all(map(nonempty, criteria)):
            return tuple(str(i) for i in range(len(criteria)))
    raise ValueError("invalid question type or score criteria")


def label_key(kind, value):
    if kind == "noul":
        if type(value) is bool:
            return value
        if isinstance(value, str) and value in ("no", "yes"):
            return value == "yes"
    elif kind == "score" and type(value) is int:
        return str(value)
    elif kind == "choice" and isinstance(value, str):
        return value
    raise ValueError(f"invalid {kind} label type or value")


def model_request(record):
    state, questions, labels = record["state"], record["questions"], record["labels"]
    if not isinstance(state, (str, dict)):
        raise ValueError("state must be a string or JSON object")
    check_state(state)
    if (not isinstance(questions, dict) or not questions or not all(map(nonempty, questions))
            or not isinstance(labels, dict) or labels.keys() != questions.keys()):
        raise ValueError("question and label keys must match exactly")
    for qid, question in questions.items():
        keys = question_keys(question)
        if not isinstance(labels[qid], dict) or "value" not in labels[qid]:
            raise ValueError("label must contain a value")
        if label_key(question["type"], labels[qid]["value"]) not in keys:
            raise ValueError("label is outside the candidates")
    return {"state": state, "questions": questions}
