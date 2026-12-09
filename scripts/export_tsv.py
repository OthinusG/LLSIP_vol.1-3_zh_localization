#!/usr/bin/env python3
"""Export a dialogue scene or a system text kind to a TSV work file."""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corpus_lib as cl

COLUMNS = [
    "id", "kind", "volume", "scene", "path", "file",
    "entry", "row", "offset", "key",
    "speaker_ja", "voice", "flag", "ja", "zh", "in_scope",
]


def source_value(entry, field):
    value = entry["source"].get(field)
    return "" if value is None else str(value)


def row_values(entry):
    return {
        "id": entry["id"],
        "kind": entry["kind"],
        "volume": cl.volume_of(entry),
        "scene": cl.scene_of(entry) if entry["kind"] in ("dialogue", "speaker") else "",
        "path": entry["source"]["path"],
        "file": cl.file_name(entry),
        "entry": source_value(entry, "entry"),
        "row": source_value(entry, "row"),
        "offset": source_value(entry, "offset"),
        "key": source_value(entry, "key"),
        "speaker_ja": entry.get("speaker_ja", ""),
        "voice": entry.get("voice", ""),
        "flag": entry.get("flag", ""),
        "in_scope": "1" if cl.in_translation_scope(entry) else "0",
        "ja": entry["ja"],
        "zh": entry["zh"],
    }


def scene_sort_key(entry):
    file_order = 0 if cl.file_name(entry).endswith("_table.cpk") else 1
    row = entry["source"].get("row")
    kind_order = 0 if entry["kind"] == "speaker" else 1
    return (file_order, row if row is not None else -1, kind_order, entry["id"])


def system_sort_key(entry):
    offset = entry["source"].get("offset")
    return (entry["source"]["path"], offset if offset is not None else -1, entry["id"])


def write_tsv(path, entries):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        for entry in entries:
            writer.writerow(row_values(entry))
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", default=str(cl.DEFAULT_CORPUS))
    parser.add_argument("--volume", required=True, choices=cl.VOLUMES)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--scene", help="scene name without _table/_script_pac suffix")
    group.add_argument("--kind", help="system kind, e.g. eboot_japanese_candidate")
    parser.add_argument("--out", help="output TSV path")
    args = parser.parse_args()

    data = cl.load_corpus(args.corpus)
    entries = data["entries"]

    if args.scene:
        selected = [
            e for e in entries
            if e["kind"] in ("dialogue", "speaker")
            and cl.volume_of(e) == args.volume
            and cl.scene_of(e) == args.scene
        ]
        if not selected:
            sys.exit(f"scene not found: {args.volume}/{args.scene}")
        selected.sort(key=scene_sort_key)
        default = cl.ROOT / "tsv" / args.volume / f"{args.scene}.tsv"
    else:
        if args.kind not in cl.LOCATOR_FIELDS or args.kind in ("dialogue", "speaker"):
            sys.exit(f"unknown system kind: {args.kind}")
        selected = [
            e for e in entries
            if e["kind"] == args.kind and cl.volume_of(e) == args.volume
        ]
        selected.sort(key=system_sort_key)
        default = cl.ROOT / "tsv" / "system" / f"{args.volume}_{args.kind}.tsv"

    out = Path(args.out) if args.out else default
    write_tsv(out, selected)

    non_empty = sum(1 for e in selected if e["ja"].strip())
    in_scope = sum(1 for e in selected if cl.in_translation_scope(e))
    print(f"wrote {len(selected)} rows ({non_empty} non-empty ja, {in_scope} in scope) to {out}")


if __name__ == "__main__":
    main()
