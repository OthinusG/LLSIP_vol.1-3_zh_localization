"""Shared helpers for the LLSIP corpus tooling."""

from __future__ import annotations

import hashlib
import json
import os
import re
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CORPUS = ROOT / "all_text_ja_zh.json"
DEFAULT_DIGEST = ROOT / "analysis" / "source_digest.txt"

VOLUMES = ("PCSG00422", "PCSG00423", "PCSG00424")
VOLUME_TITLES = {
    "PCSG00422": "Vol.1 Printemps",
    "PCSG00423": "Vol.2 BiBi",
    "PCSG00424": "Vol.3 lily white",
}

LOCATOR_FIELDS = {
    "dialogue": ("entry", "row", "offset"),
    "speaker": ("entry", "row", "offset"),
    "eboot_japanese_candidate": ("offset",),
    "eboot_other_candidate": ("offset",),
    "dlc_info": ("key", "offset"),
    "media_table": ("key", "offset"),
    "psf": ("key", "offset"),
    "name_table": ("key", "offset"),
    "xml": ("key", "offset"),
    "trophy": ("key", "offset"),
}

TROPHY_TRANSLATABLE_FIELDS = {"name", "detail", "title-name", "title-detail"}

CJK_RE = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff]")


def load_corpus(path=DEFAULT_CORPUS):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def write_corpus(data, path=DEFAULT_CORPUS):
    path = Path(path)
    text = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=path.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
            f.write(text)
        os.replace(tmp, path)
    except BaseException:
        os.unlink(tmp)
        raise


def volume_of(entry):
    match = re.search(r"PCSG\d+", entry["source"]["path"])
    return match.group(0) if match else ""


def file_name(entry):
    return entry["source"]["path"].rsplit("/", 1)[-1]


def scene_of(entry):
    name = file_name(entry)
    for suffix in ("_table.cpk", "_script_pac.cpk"):
        if name.endswith(suffix):
            return name[: -len(suffix)]
    return name


def source_digest(entries):
    digest = hashlib.sha256()
    for entry in entries:
        record = {
            "id": entry["id"],
            "kind": entry["kind"],
            "source": entry["source"],
            "ja": entry["ja"],
        }
        digest.update(
            json.dumps(
                record,
                ensure_ascii=False,
                sort_keys=True,
                separators=(",", ":"),
            ).encode("utf-8")
        )
        digest.update(b"\n")
    return digest.hexdigest()


def read_expected_source_digest(path=DEFAULT_DIGEST):
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        key, _, value = line.partition(" ")
        if key == "source_sha256":
            return value.strip()
    return None


def trophy_field(entry):
    return entry["source"]["key"].split("/")[1]


def in_translation_scope(entry):
    kind = entry["kind"]
    if kind == "dialogue":
        return bool(entry["ja"].strip())
    if kind == "speaker":
        return True
    if kind == "eboot_japanese_candidate":
        return True
    if kind == "media_table":
        return True
    if kind == "dlc_info":
        return True
    if kind == "trophy":
        return trophy_field(entry) in TROPHY_TRANSLATABLE_FIELDS
    if kind == "psf":
        return entry["source"]["key"] in ("TITLE", "STITLE")
    if kind == "xml":
        return bool(CJK_RE.search(entry["ja"]))
    return False
