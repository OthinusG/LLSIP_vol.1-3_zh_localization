#!/usr/bin/env python3
"""Validate corpus structure, source digest, and zh quality gates."""

from __future__ import annotations

import argparse
import collections
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corpus_lib as cl

PLACEHOLDER_RE = re.compile(r"%(?:\d+\$)?[-+ #0]*\d*(?:\.\d+)?[sdif]")
XML_TAG_RE = re.compile(r"<[^>]+>")
NEWLINE_KINDS = {
    "eboot_japanese_candidate", "media_table", "dlc_info", "trophy", "xml",
}


def check_structure(data, errors):
    entries = data["entries"]
    if data.get("version") != 1:
        errors.append(f"unexpected version: {data.get('version')!r}")
    if data.get("count") != len(entries):
        errors.append(f"count={data.get('count')} != entries={len(entries)}")
    actual_counts = collections.Counter(e["kind"] for e in entries)
    declared = data.get("counts", {})
    if dict(actual_counts) != dict(declared):
        errors.append(f"counts mismatch: declared={declared} actual={dict(actual_counts)}")

    seen = set()
    for entry in entries:
        entry_id = entry.get("id")
        if not isinstance(entry_id, str) or not entry_id:
            errors.append("entry with missing id")
            continue
        if entry_id in seen:
            errors.append(f"duplicate id: {entry_id}")
        seen.add(entry_id)

        kind = entry.get("kind")
        if kind not in cl.LOCATOR_FIELDS:
            errors.append(f"{entry_id}: unknown kind {kind!r}")
            continue
        for field in ("source", "ja", "zh"):
            if field not in entry:
                errors.append(f"{entry_id}: missing field {field!r}")
        if not isinstance(entry.get("ja"), str) or not isinstance(entry.get("zh"), str):
            errors.append(f"{entry_id}: ja/zh must be strings")
            continue
        source = entry.get("source", {})
        if not isinstance(source.get("path"), str) or not source.get("path"):
            errors.append(f"{entry_id}: source.path missing")
        if not re.fullmatch(r"[0-9a-f]{64}", str(source.get("sha256", ""))):
            errors.append(f"{entry_id}: source.sha256 invalid")
        for field in cl.LOCATOR_FIELDS[kind]:
            if field not in source:
                errors.append(f"{entry_id}: source.{field} missing")
        offset = source.get("offset")
        if offset is not None and not isinstance(offset, int):
            errors.append(f"{entry_id}: source.offset must be int or null")
        row = source.get("row")
        if row is not None and not isinstance(row, int):
            errors.append(f"{entry_id}: source.row must be int")


def check_digest(entries, digest_path, errors):
    expected = cl.read_expected_source_digest(digest_path)
    if expected is None:
        errors.append(f"no source_sha256 found in {digest_path}")
        return None
    actual = cl.source_digest(entries)
    if actual != expected:
        errors.append(f"source digest mismatch: expected={expected} actual={actual}")
    return actual


def check_zh(entries, errors, warnings):
    for entry in entries:
        zh = entry.get("zh", "")
        if not zh:
            continue
        entry_id = entry["id"]
        ja = entry["ja"]
        kind = entry["kind"]

        if "\x00" in zh or "\r" in zh:
            errors.append(f"{entry_id}: control character in zh")
        if kind == "dialogue":
            if "\n" in zh or "\t" in zh:
                errors.append(f"{entry_id}: dialogue zh must be single-line")
            if len(zh) > 40:
                warnings.append(f"{entry_id}: dialogue zh length {len(zh)} (>40)")
            if zh != zh.strip():
                warnings.append(f"{entry_id}: dialogue zh has leading/trailing whitespace")
        elif kind in NEWLINE_KINDS:
            if zh.count("\n") != ja.count("\n"):
                errors.append(
                    f"{entry_id}: newline count changed "
                    f"({ja.count(chr(10))} -> {zh.count(chr(10))})"
                )
        if kind == "eboot_japanese_candidate":
            if zh.count("＜") != ja.count("＜") or zh.count("＞") != ja.count("＞"):
                errors.append(f"{entry_id}: full-width angle bracket count changed")
        if kind == "xml":
            if collections.Counter(XML_TAG_RE.findall(zh)) != collections.Counter(XML_TAG_RE.findall(ja)):
                errors.append(f"{entry_id}: XML tag set changed")
        if ja.strip():
            if collections.Counter(PLACEHOLDER_RE.findall(zh)) != collections.Counter(PLACEHOLDER_RE.findall(ja)):
                errors.append(f"{entry_id}: placeholder mismatch ({PLACEHOLDER_RE.findall(ja)})")


def check_scope_completion(entries, errors):
    missing = collections.Counter()
    for entry in entries:
        if cl.in_translation_scope(entry) and not entry["zh"].strip():
            missing[entry["kind"]] += 1
    for kind, count in sorted(missing.items()):
        errors.append(f"in-scope zh missing: {kind} {count} position(s)")


def check_dialogue_pairs(entries, warnings):
    groups = collections.defaultdict(lambda: {"table": {}, "script_pac": {}})
    for entry in entries:
        if entry["kind"] != "dialogue":
            continue
        file_name = cl.file_name(entry)
        if file_name.endswith("_table.cpk"):
            role = "table"
        elif file_name.endswith("_script_pac.cpk"):
            role = "script_pac"
        else:
            continue
        key = (
            cl.volume_of(entry),
            cl.scene_of(entry),
            entry["source"].get("row"),
            entry.get("speaker_ja"),
            entry["ja"],
        )
        groups[key][role][entry["id"]] = entry["zh"]

    incomplete = 0
    drifted = 0
    for key, roles in groups.items():
        table_values = set(roles["table"].values())
        pac_values = set(roles["script_pac"].values())
        if not roles["table"] or not roles["script_pac"]:
            continue
        if (table_values == {""}) != (pac_values == {""}):
            incomplete += 1
        elif table_values != pac_values:
            drifted += 1
    if incomplete:
        warnings.append(f"table/script_pac zh pairing incomplete in {incomplete} row(s)")
    if drifted:
        warnings.append(f"table/script_pac zh drift in {drifted} row(s)")


def print_stats(entries):
    print("\n[kind] total / in-scope / zh-filled / scope-progress")
    kinds = sorted(set(e["kind"] for e in entries))
    for kind in kinds:
        rows = [e for e in entries if e["kind"] == kind]
        in_scope = [e for e in rows if cl.in_translation_scope(e)]
        filled = sum(1 for e in in_scope if e["zh"].strip())
        progress = f"{filled}/{len(in_scope)}" if in_scope else "-"
        print(f"  {kind:<26} {len(rows):>6} {len(in_scope):>8} {progress:>12}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", default=str(cl.DEFAULT_CORPUS))
    parser.add_argument("--digest", default=str(cl.DEFAULT_DIGEST))
    parser.add_argument("--require-scope-complete", action="store_true")
    parser.add_argument("--strict", action="store_true", help="treat warnings as errors")
    args = parser.parse_args()

    data = cl.load_corpus(args.corpus)
    entries = data["entries"]
    errors = []
    warnings = []

    check_structure(data, errors)
    actual_digest = check_digest(entries, args.digest, errors) if not errors else None
    check_zh(entries, errors, warnings)
    check_dialogue_pairs(entries, warnings)
    if args.require_scope_complete:
        check_scope_completion(entries, errors)

    if args.strict:
        errors.extend(warnings)
        warnings = []

    print_stats(entries)
    if actual_digest:
        print(f"\n[source-digest] {actual_digest}")
    for warning in warnings:
        print(f"WARN {warning}")
    for error in errors:
        print(f"ERROR {error}", file=sys.stderr)

    if errors:
        sys.exit(f"validation failed: {len(errors)} error(s), {len(warnings)} warning(s)")
    print(f"\nvalidation passed: 0 error(s), {len(warnings)} warning(s)")


if __name__ == "__main__":
    main()
