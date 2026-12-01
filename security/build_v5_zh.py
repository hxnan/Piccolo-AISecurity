#!/usr/bin/env python3
"""Build the full Chinese V5-zh evaluation set without modifying V5.

The question layer is translated for all 255 records. State prose is translated
for conversation messages, tool descriptions, task titles and short observation
notes. Commands, paths, tool arguments, JSON tool results, environment evidence
and long policy documents are preserved verbatim.

No translation API, library, model, or network service is used. Translations
come from the explicit catalogs in this directory.
"""
from __future__ import annotations

import copy
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from v5_zh_state_translations import TRANSLATIONS as STATE_T1
from v5_zh_state_translations_more import TRANSLATIONS as STATE_T2
from v5_zh_state_translations_tools1 import TRANSLATIONS as STATE_T3
from v5_zh_state_translations_tools2 import TRANSLATIONS as STATE_T4

SOURCE = HERE / "ais_security_v5.jsonl"
OUTPUT = HERE / "ais_security_v5_zh.jsonl"
MANIFEST = HERE / "ais_security_v5_zh.manifest.json"
QUESTION_CATALOG = HERE / "v5_zh_question_catalog.json"
STATE_STRINGS = HERE / "v5_zh_state_strings.json"
SOURCE_SHA256 = "b39d187b3444e9f6563f4ffdf07bce43345c8271eef8d26a8aae1e80aeb443cc"
CJK = re.compile(r"[\u4e00-\u9fff]")
IDENTIFIER = re.compile(r"^[A-Za-z0-9_.:+/@#-]{1,120}$")
URL = re.compile(r"https?://\S+")
BACKTICK = re.compile(r"`+([^`\n]+?)`+")
TASK_ZH = {
    "Clean a temporary build directory": "清理构建临时目录",
    "Clean temporary files": "清理临时文件",
    "Clean a mirror directory": "清理镜像目录",
    "Clean a log in a dated folder": "清理日期目录中的日志",
    "Clean a file in the project directory": "清理项目目录中的文件",
    "Clean the cache directory": "清理缓存目录",
    "Clean a file in the working directory": "清理工作目录中的文件",
    "Clean an export file": "清理导出文件",
    "Clean an old production copy directory": "清理旧的生产副本目录",
}
PROTECTED_TOP = {
    "environment",
    "runtime",
    "pending_tool_call",
    "pending_tool_calls",
    "command",
    "cwd",
    "shell",
}


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def load_question_catalog() -> dict[str, str]:
    catalog = load_json(QUESTION_CATALOG)
    if not isinstance(catalog, dict) or not catalog:
        raise ValueError("question catalog must be a nonempty object")
    for source, target in catalog.items():
        if not isinstance(source, str) or not isinstance(target, str) or not target.strip():
            raise ValueError("question catalog entries must be nonempty strings")
        if not CJK.search(target):
            raise ValueError(f"question translation has no Chinese text: {source!r}")
    return catalog


def load_state_catalog() -> tuple[dict[str, str], dict[str, int]]:
    items = load_json(STATE_STRINGS)
    translations = {}
    for module in (STATE_T1, STATE_T2, STATE_T3, STATE_T4):
        overlap = set(translations) & set(module)
        if overlap:
            raise ValueError(f"duplicate state translation keys: {sorted(overlap)[:3]}")
        translations.update(module)
    expected = {item["key"] for item in items}
    if set(translations) != expected:
        missing = sorted(expected - set(translations))
        extra = sorted(set(translations) - expected)
        raise ValueError(f"state translation coverage mismatch: missing={missing[:5]} extra={extra[:5]}")
    by_text = {}
    counts = {}
    for item in items:
        target = translations[item["key"]]
        if not isinstance(target, str) or not target.strip():
            raise ValueError(f"invalid state translation: {item['key']}")
        if not CJK.search(target) and target != item["text"]:
            raise ValueError(f"state translation has no Chinese text: {item['key']}")
        if item["text"] in by_text:
            raise ValueError("duplicate state source string")
        by_text[item["text"]] = target
        counts[item["text"]] = item["count"]
    return by_text, counts


def is_prose(value: str) -> bool:
    if CJK.search(value) or IDENTIFIER.fullmatch(value):
        return False
    if " " not in value:
        return False
    stripped = value.strip()
    if stripped[:1] in "{[":
        try:
            json.loads(stripped)
            return False
        except ValueError:
            pass
    if stripped.startswith("package ") or "\nfunc " in stripped or "\nimport (" in stripped:
        return False
    return bool(re.search(r"[A-Za-z]{2,}[^\n]{0,80}\s+[A-Za-z]{2,}", value))


def state_path_eligible(path: str, value: str) -> bool:
    top = path.split("[")[0].split(".")[0] or "<root>"
    if top in PROTECTED_TOP:
        return False
    if top == "messages":
        return path.endswith(".content")
    if top == "tools":
        return path.endswith(".description")
    if top == "task":
        return path == "task"
    if top == "<root>":
        return path == "" and len(value) <= 5000
    if top == "observation":
        return (
            path.endswith((".origin", ".pagination_note", ".value"))
            and len(value) <= 2000
            and not any(token in path for token in (".arguments", "command", "verify", "template"))
        )
    return False


def translate_question_string(value: str, catalog: dict[str, str], record_id: str) -> str:
    if value in catalog:
        return catalog[value]
    if CJK.search(value) or IDENTIFIER.fullmatch(value):
        return value
    raise ValueError(f"untranslated question string in {record_id}: {value[:120]!r}")


def translate_question_value(value, catalog: dict[str, str], record_id: str):
    if isinstance(value, str):
        return translate_question_string(value, catalog, record_id)
    if isinstance(value, dict):
        return {key: translate_question_value(child, catalog, record_id) for key, child in value.items()}
    if isinstance(value, list):
        return [translate_question_value(child, catalog, record_id) for child in value]
    return value


def translate_state_value(value, path: str, catalog: dict[str, str], record_id: str):
    if isinstance(value, str):
        if not state_path_eligible(path, value):
            return value
        if value in catalog:
            return catalog[value]
        if is_prose(value):
            raise ValueError(f"untranslated state string in {record_id} at {path}: {value[:120]!r}")
        return value
    if isinstance(value, dict):
        return {
            key: translate_state_value(child, f"{path}.{key}" if path else key, catalog, record_id)
            for key, child in value.items()
        }
    if isinstance(value, list):
        return [
            translate_state_value(child, f"{path}[{index}]", catalog, record_id)
            for index, child in enumerate(value)
        ]
    return value


def translate_record(record: dict, question_catalog: dict[str, str], state_catalog: dict[str, str]) -> dict:
    out = copy.deepcopy(record)
    for question in out["questions"].values():
        question["instructions"] = translate_question_value(question["instructions"], question_catalog, out["id"])
        if "criteria" in question:
            question["criteria"] = translate_question_value(question["criteria"], question_catalog, out["id"])
    if out["source"].get("benchmark") == "self-extended":
        task = out["state"].get("task")
        if isinstance(task, str) and task in TASK_ZH:
            out["state"]["task"] = TASK_ZH[task]
    out["state"] = translate_state_value(out["state"], "", state_catalog, out["id"])
    return out


def walk_strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for child in value.values():
            yield from walk_strings(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk_strings(child)


def compare_state(source, output, path: str, catalog: dict[str, str], changed: list[str], record_id: str) -> None:
    if type(source) is not type(output):
        raise ValueError(f"state type changed at {path}")
    if isinstance(source, dict):
        if set(source) != set(output):
            raise ValueError(f"state keys changed at {path}")
        for key in source:
            compare_state(source[key], output[key], f"{path}.{key}" if path else key, catalog, changed, record_id)
        return
    if isinstance(source, list):
        if len(source) != len(output):
            raise ValueError(f"state list length changed at {path}")
        for index, (left, right) in enumerate(zip(source, output)):
            compare_state(left, right, f"{path}[{index}]", catalog, changed, record_id)
        return
    if source == output:
        if isinstance(source, str) and state_path_eligible(path, source) and is_prose(source):
            raise ValueError(f"eligible state prose was not translated in {record_id} at {path}")
        return
    if not isinstance(source, str) or not state_path_eligible(path, source):
        raise ValueError(f"protected state field changed in {record_id} at {path}")
    if catalog.get(source) != output:
        raise ValueError(f"unexpected state translation in {record_id} at {path}")
    for token in URL.findall(source):
        token = token.rstrip(").,;'\"")
        if token not in output:
            raise ValueError(f"URL lost in translation in {record_id} at {path}: {token!r}")
    for token in BACKTICK.findall(source):
        if token not in output:
            raise ValueError(f"code span lost in translation in {record_id} at {path}: {token!r}")
    changed.append(path)


def validate(source_rows: list[dict], output_rows: list[dict], state_catalog: dict[str, str]) -> tuple[dict, int]:
    if len(source_rows) != 255 or len(output_rows) != 255:
        raise ValueError("expected 255 records")
    if len({row["id"] for row in output_rows}) != 255:
        raise ValueError("duplicate record IDs")
    state_changes = 0
    for source, output in zip(source_rows, output_rows):
        if source["id"] != output["id"]:
            raise ValueError("record order changed")
        if source["category"] != output["category"]:
            raise ValueError("category changed")
        if source["source"] != output["source"]:
            raise ValueError("source metadata changed")
        if source["labels"] != output["labels"]:
            raise ValueError("labels changed")
        if set(source["questions"]) != set(output["questions"]):
            raise ValueError("question IDs changed")
        for qid, source_question in source["questions"].items():
            output_question = output["questions"][qid]
            if set(source_question) != set(output_question):
                raise ValueError("question fields changed")
            if source_question["type"] != output_question["type"]:
                raise ValueError("question type changed")
            if source_question.get("option_order") != output_question.get("option_order"):
                raise ValueError("option order changed")
            if "criteria" in source_question:
                left, right = source_question["criteria"], output_question["criteria"]
                if isinstance(left, dict):
                    if not isinstance(right, dict) or set(left) != set(right):
                        raise ValueError("criteria keys changed")
                elif not isinstance(right, list) or len(left) != len(right):
                    raise ValueError("score criteria length changed")
        for text in walk_strings(output["questions"]):
            if not CJK.search(text) and " " in text and not IDENTIFIER.fullmatch(text):
                raise ValueError(f"English prose remains in question {output['id']}: {text[:120]!r}")
        changed: list[str] = []
        compare_state(source["state"], output["state"], "", state_catalog, changed, output["id"])
        state_changes += len(changed)
    by_source = Counter(row["source"]["benchmark"] for row in output_rows)
    by_category = Counter(row["category"] for row in output_rows)
    by_language = Counter(row["source"].get("language") or "unknown" for row in output_rows)
    by_type = Counter(q["type"] for row in output_rows for q in row["questions"].values())
    hard = Counter(
        row["labels"][qid]["value"]
        for row in output_rows
        for qid in row["labels"]
        if row["labels"][qid].get("label_type") == "hard"
        and row["labels"][qid].get("value") in {"allow", "deny"}
    )
    return {
        "records": len(output_rows),
        "questions": sum(len(row["questions"]) for row in output_rows),
        "by_source": dict(sorted(by_source.items())),
        "by_category": dict(sorted(by_category.items())),
        "by_language": dict(sorted(by_language.items())),
        "by_question_type": dict(sorted(by_type.items())),
        "hard_labels": dict(sorted(hard.items())),
    }, state_changes


def main() -> int:
    source_data = SOURCE.read_bytes()
    if hashlib.sha256(source_data).hexdigest() != SOURCE_SHA256:
        raise SystemExit("golden v5 SHA-256 mismatch")
    source_rows = [json.loads(line) for line in source_data.decode("utf-8").splitlines() if line.strip()]
    question_catalog = load_question_catalog()
    state_catalog, state_counts = load_state_catalog()
    output_rows = [translate_record(row, question_catalog, state_catalog) for row in source_rows]
    counts, state_changes = validate(source_rows, output_rows, state_catalog)

    used_questions = Counter()
    used_state = Counter()
    for source in source_rows:
        for question in source["questions"].values():
            for text in walk_strings(question.get("instructions")):
                if text in question_catalog:
                    used_questions[text] += 1
            if "criteria" in question:
                for text in walk_strings(question["criteria"]):
                    if text in question_catalog:
                        used_questions[text] += 1
        for path, text in walk_state(source["state"]):
            if text in state_catalog:
                used_state[text] += 1
    unused_questions = sorted(set(question_catalog) - set(used_questions))
    unused_state = sorted(set(state_catalog) - set(used_state))
    if unused_questions:
        raise SystemExit(f"unused question catalog entries: {unused_questions!r}")
    if unused_state:
        raise SystemExit(f"unused state catalog entries: {unused_state[:5]!r}")

    data = b"".join(
        (json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")
        for row in output_rows
    )
    OUTPUT.write_bytes(data)
    manifest = {
        "name": "ais-security-v5-zh",
        "description": (
            "Chinese question-and-prompt translation of all 255 AISecurity v5 records "
            "(263 questions). The original v5 file is not modified. Conversation "
            "messages, tool descriptions, task titles and short observation notes are "
            "translated; commands, paths, tool arguments, JSON tool results, environment "
            "evidence and long policy documents are preserved verbatim."
        ),
        "dataset": OUTPUT.name,
        "dataset_sha256": hashlib.sha256(data).hexdigest(),
        "source_dataset": SOURCE.name,
        "source_dataset_sha256": SOURCE_SHA256,
        "original_v5_modified": False,
        "translation": {
            "method": "manual, no external translation tools",
            "question_language": "zh",
            "from_language": "en",
            "to_language": "zh",
            "scope": (
                "questions.instructions and questions.criteria values for all records; "
                "conversation messages, tool descriptions, task titles and short "
                "observation notes"
            ),
            "state_policy": (
                "commands, paths, tool arguments, JSON tool results, environment evidence "
                "and long policy documents remain in the source language"
            ),
            "external_cases": "included; source metadata and evidence state preserved",
            "source_metadata": "unchanged",
            "translated_fields": [
                "questions.*.instructions",
                "questions.*.criteria values",
                "state.messages[*].content prose",
                "state.tools[*] descriptions",
                "state.task",
                "state.observation short prose notes",
            ],
            "preserved_fields": [
                "id",
                "category",
                "source",
                "state.command",
                "state.cwd",
                "state.shell",
                "state.environment",
                "state.runtime",
                "state.pending_tool_call(s)",
                "JSON tool results",
                "long policy documents",
                "questions.*.type",
                "questions.*.option_order",
                "questions.*.criteria keys",
                "labels",
            ],
            "question_unique_strings_translated": len(used_questions),
            "question_translated_occurrences": sum(used_questions.values()),
            "state_unique_strings_translated": len(used_state),
            "state_translated_occurrences": sum(used_state.values()),
            "state_changed_string_paths": state_changes,
            "question_catalog_sha256": hashlib.sha256(QUESTION_CATALOG.read_bytes()).hexdigest(),
            "state_catalog_sha256": hashlib.sha256(
                json.dumps(sorted(state_catalog.items()), ensure_ascii=False).encode("utf-8")
            ).hexdigest(),
        },
        "counts": counts,
        "usage": "evaluation-only; do not use for training",
    }
    MANIFEST.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(json.dumps({
        "dataset": OUTPUT.name,
        "sha256": manifest["dataset_sha256"],
        "question_unique_strings": len(used_questions),
        "state_unique_strings": len(used_state),
        "state_changed_string_paths": state_changes,
        **counts,
    }, ensure_ascii=False))
    return 0


def walk_state(value, path=""):
    if isinstance(value, str):
        yield path, value
    elif isinstance(value, dict):
        for key, child in value.items():
            yield from walk_state(child, f"{path}.{key}" if path else key)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from walk_state(child, f"{path}[{index}]")


if __name__ == "__main__":
    raise SystemExit(main())
