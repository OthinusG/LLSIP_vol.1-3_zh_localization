#!/usr/bin/env python3
"""Apply zh fields from TSV work files back into the corpus.

Only the zh column is written. Every other column is validated against the
corpus so a stale or hand-edited TSV cannot corrupt protected fields.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corpus_lib as cl

PROTECTED_COLUMNS = [
    "kind", "volume", "scene", "path", "file",
    "entry", "row", "offset", "key",
    "speaker_ja", "voice", "flag", "ja",
]


def expected_value(entry, column):
    if column in entry:
        value = entry[column]
    elif column in ("volume", "scene", "file"):
        value = {
            "volume": cl.volume_of(entry),
            "scene": cl.scene_of(entry) if entry["kind"] in ("dialogue", "speaker") else "",
            "file": cl.file_name(entry),
        }[column]
    else:
        value = entry["source"].get(column)
    return "" if value is None else str(value)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tsv", nargs="+")
    parser.add_argument("--corpus", default=str(cl.DEFAULT_CORPUS))
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    data = cl.load_corpus(args.corpus)
    by_id = {e["id"]: e for e in data["entries"]}
    updates = {}
    errors = []

    for tsv_path in args.tsv:
        with open(tsv_path, "r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f, delimiter="\t")
            missing = {"id", "ja", "zh"} - set(reader.fieldnames or [])
            if missing:
                errors.append(f"{tsv_path}: missing columns {sorted(missing)}")
                continue
            for line_no, row in enumerate(reader, 2):
                entry_id = row["id"]
                entry = by_id.get(entry_id)
                if entry is None:
                    errors.append(f"{tsv_path}:{line_no}: unknown id {entry_id!r}")
                    continue
                if entry_id in updates:
                    errors.append(f"{tsv_path}:{line_no}: duplicate id {entry_id!r}")
                    continue
                if row["ja"] != entry["ja"]:
                    errors.append(
                        f"{tsv_path}:{line_no}: ja mismatch for {entry_id!r} "
                        "(source text is read-only; re-export the TSV)"
                    )
                    continue
                for column in PROTECTED_COLUMNS:
                    if column not in row:
                        continue
                    if row[column] != expected_value(entry, column):
                        errors.append(
                            f"{tsv_path}:{line_no}: protected column {column!r} "
                            f"mismatch for {entry_id!r}"
                        )
                        break
                else:
                    zh = row["zh"]
                    if "\r" in zh or "\x00" in zh:
                        errors.append(f"{tsv_path}:{line_no}: invalid control character in zh")
                        continue
                    if entry["kind"] == "dialogue" and ("\n" in zh or "\t" in zh):
                        errors.append(f"{tsv_path}:{line_no}: dialogue zh must be single-line")
                        continue
                    updates[entry_id] = zh

    if errors:
        for error in errors:
            print(f"ERROR {error}", file=sys.stderr)
        sys.exit(f"aborted with {len(errors)} error(s); corpus not written")

    changed = 0
    for entry_id, zh in updates.items():
        entry = by_id[entry_id]
        if entry["zh"] != zh:
            entry["zh"] = zh
            changed += 1

    if args.dry_run:
        print(f"dry-run: {len(updates)} rows read, {changed} zh field(s) would change")
        return

    if changed:
        cl.write_corpus(data, args.corpus)
    print(f"applied {len(updates)} rows, {changed} zh field(s) changed")


if __name__ == "__main__":
    main()
