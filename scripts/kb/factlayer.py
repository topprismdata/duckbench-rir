#!/usr/bin/env python3
"""Streaming reader for the JSONL fact layer.

The authoritative graph lives in ``kb/data/*.jsonl``.  Frozen Decisions embed a
``brief_snapshot`` whose item data can itself contain an earlier Decision's
snapshot; the observed file grew to 3.79 GB with lines of 435 MB, 870 MB and
1.74 GB.  Loading the file with ``read_text()`` (or parsing those lines whole)
exhausts memory in validate/build/growth/brief.

This module reads one line at a time and, for a Decision line large enough to
matter, replaces only the top-level ``brief_snapshot`` value with a small stub
that keeps the identity fields (``digest``, ``snapshot_id``).  The bytes on disk
are never changed: the full snapshot remains in ``kb/data/knowledge.jsonl`` and
is still reachable by a targeted reader.  The projection is deterministic for a
given line, so every reader computes the same entity digest/snapshot_id.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

#: lines below this size are parsed as-is; the giant snapshots start at ~24 KB of
#: entity data and reach hundreds of MB, so the threshold leaves ordinary records
#: (including small frozen decisions used in tests) untouched.
PROJECT_THRESHOLD = 2_000_000
PREFIX_WINDOW = 20_000
SUFFIX_ANCHOR = b'}, "fingerprint": {"algorithm"'
_BRIEF_KEY = b'"brief_snapshot":'
_OMITTED_DIGEST_RE = re.compile(rb'"digest":\s*"([0-9a-f]{64})"')
_OMITTED_SID_RE = re.compile(rb'"snapshot_id":\s*"([^"]+)"')


def _project_line(raw: bytes) -> bytes:
    """Return ``raw`` or a copy with the top-level brief_snapshot stubbed."""
    if len(raw) <= PROJECT_THRESHOLD:
        return raw
    head = raw[:PREFIX_WINDOW]
    if b'"type": "Decision"' not in raw[:600] or _BRIEF_KEY not in head:
        return raw
    key_pos = raw.find(_BRIEF_KEY)
    value_pos = raw.find(b"{", key_pos + len(_BRIEF_KEY))
    if value_pos < 0:
        return raw
    # The serialized field order of decide.freeze puts "fingerprint" directly after
    # brief_snapshot."  rfind from the end is O(1) C-level work; a brace scanner in
    # Python over a 1.7 GB string takes minutes.
    close_anchor = raw.rfind(SUFFIX_ANCHOR)
    if close_anchor <= value_pos:
        return raw
    preview = raw[value_pos:value_pos + 2048]
    digest = _OMITTED_DIGEST_RE.search(preview)
    sid = _OMITTED_SID_RE.search(preview)
    stub = {
        "_omitted": "brief_snapshot projected by factlayer (full bytes remain in kb/data/knowledge.jsonl)",
        "original_bytes": close_anchor - value_pos + 1,
        "digest": digest.group(1).decode() if digest else None,
        "snapshot_id": sid.group(1).decode() if sid else None,
    }
    projected = (raw[:value_pos]
                 + json.dumps(stub, ensure_ascii=False, separators=(",", ":")).encode()
                 + raw[close_anchor + 1:])
    try:
        obj = json.loads(projected)
        suffix = raw[close_anchor + 1:]
        fp = re.compile(rb'"fingerprint":\s*\{"algorithm":\s*"sha256",\s*"value":\s*"([0-9a-f]{64})"').search(suffix)
        ok = (len(suffix) < 8192
              and isinstance(obj, dict)
              and isinstance(obj.get("data"), dict)
              and (obj["data"].get("brief_snapshot") or {}).get("_omitted")
              and (fp is None or fp.group(1).decode().startswith(str(obj.get("id", "")).split(":")[-1])))
    except json.JSONDecodeError:
        ok = False
    if not ok:
        # unexpected geometry: fall back to the full parse rather than mis-splicing
        return raw
    return projected


def loads_line(raw: bytes):
    if isinstance(raw, str):
        raw = raw.encode("utf-8")
    projected = _project_line(raw.rstrip(b"\r\n"))
    return json.loads(projected)


def iter_entities(path: Path):
    """Yield (lineno, obj) for each non-empty JSONL line, streaming and projected."""
    with open(path, "rb") as fh:
        for lineno, raw in enumerate(fh, 1):
            if not raw.strip():
                continue
            try:
                yield lineno, loads_line(raw)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{lineno}: {exc}") from exc


def load_entities(path: Path) -> list[dict]:
    return [obj for _, obj in iter_entities(path)]


def scan_file(path: Path, parse: bool = True):
    """Hash the file bytes and optionally parse its entities in one streaming pass."""
    h = hashlib.sha256()
    entities = []
    with open(path, "rb") as fh:
        for lineno, raw in enumerate(fh, 1):
            h.update(raw)
            if not parse or not raw.strip():
                continue
            try:
                entities.append(loads_line(raw))
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{lineno}: {exc}") from exc
    return h.hexdigest(), entities
