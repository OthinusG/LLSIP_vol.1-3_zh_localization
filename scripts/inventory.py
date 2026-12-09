#!/usr/bin/env python3
"""Print corpus statistics and optionally write the per-scene index."""

from __future__ import annotations

import argparse
import collections
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corpus_lib as cl


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", default=str(cl.DEFAULT_CORPUS))
    parser.add_argument("--digest", default=str(cl.DEFAULT_DIGEST))
    parser.add_argument("--scene-index", metavar="PATH")
    args = parser.parse_args()

    data = cl.load_corpus(args.corpus)
    entries = data["entries"]

    print(f"corpus: {args.corpus}")
    print(f"version={data['version']} count={data['count']} entries={len(entries)}")

    kind_counts = collections.Counter(e["kind"] for e in entries)
    print("\n[kind] total / in-scope / empty-ja / cjk-ja / unique-ja(non-empty)")
    for kind in sorted(kind_counts):
        rows = [e for e in entries if e["kind"] == kind]
        in_scope = sum(1 for e in rows if cl.in_translation_scope(e))
        empty = sum(1 for e in rows if not e["ja"].strip())
        cjk = sum(1 for e in rows if cl.CJK_RE.search(e["ja"]))
        unique = len(set(e["ja"] for e in rows if e["ja"].strip()))
        print(f"  {kind:<26} {len(rows):>6} {in_scope:>8} {empty:>8} {cjk:>7} {unique:>9}")

    print("\n[volume] total entries / in-scope / dialogue non-empty / scenes")
    for volume in cl.VOLUMES:
        rows = [e for e in entries if cl.volume_of(e) == volume]
        in_scope = sum(1 for e in rows if cl.in_translation_scope(e))
        dialogue = [
            e for e in rows
            if e["kind"] == "dialogue" and e["ja"].strip()
        ]
        scenes = sorted(set(
            cl.scene_of(e) for e in rows
            if e["kind"] in ("dialogue", "speaker")
        ))
        print(
            f"  {volume} ({cl.VOLUME_TITLES[volume]}): "
            f"{len(rows)} / {in_scope} / {len(dialogue)} / {len(scenes)}"
        )

    dialogue = [e for e in entries if e["kind"] == "dialogue"]
    non_empty = [e for e in dialogue if e["ja"].strip()]
    unique_texts = len(set(e["ja"] for e in non_empty))
    unique_pairs = len(set((e.get("speaker_ja"), e["ja"]) for e in non_empty))
    print("\n[dialogue]")
    print(
        f"  positions={len(dialogue)} non-empty={len(non_empty)} "
        f"empty={len(dialogue) - len(non_empty)}"
    )
    print(
        f"  unique-texts={unique_texts} unique-(speaker,text)={unique_pairs} "
        f"speakers={len(set(e['ja'] for e in entries if e['kind'] == 'speaker'))}"
    )

    print("\n[scope]")
    scope_total = sum(1 for e in entries if cl.in_translation_scope(e))
    print(f"  in-scope positions={scope_total} out-of-scope={len(entries) - scope_total}")

    digest = cl.source_digest(entries)
    expected = cl.read_expected_source_digest(args.digest)
    status = "MATCH" if expected == digest else f"MISMATCH (expected={expected})"
    print(f"\n[source-digest] {digest} {status}")

    if args.scene_index:
        write_scene_index(entries, args.scene_index)


def write_scene_index(entries, path):
    volume = cl.VOLUMES[0]
    scenes = sorted(set(
        cl.scene_of(e) for e in entries
        if cl.volume_of(e) == volume and e["kind"] in ("dialogue", "speaker")
    ))
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    lines = ["scene\tpositions\tnon_empty\tunique_texts\tspeaker_rows\tfiles"]
    for scene in scenes:
        rows = [
            e for e in entries
            if cl.volume_of(e) == volume and cl.scene_of(e) == scene
        ]
        dialogue = [e for e in rows if e["kind"] == "dialogue"]
        speakers = [e for e in rows if e["kind"] == "speaker"]
        has_table = any(cl.file_name(e).endswith("_table.cpk") for e in rows)
        has_pac = any(cl.file_name(e).endswith("_script_pac.cpk") for e in rows)
        files = "both" if has_table and has_pac else ("table" if has_table else "pac")
        non_empty = [e for e in dialogue if e["ja"].strip()]
        lines.append(
            "\t".join([
                scene,
                str(len(dialogue)),
                str(len(non_empty)),
                str(len(set(e["ja"] for e in non_empty))),
                str(len(speakers)),
                files,
            ])
        )
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\n[scene-index] wrote {len(scenes)} scenes to {out}")


if __name__ == "__main__":
    main()
