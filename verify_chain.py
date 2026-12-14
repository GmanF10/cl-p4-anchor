#!/usr/bin/env python3
"""Check an append-only, hash-chained ledger file (heads.jsonl).

Standard library only, Python 3.8+.

    python3 verify_chain.py [heads.jsonl]

Exit status 0 if the chain is valid, 1 if it is not, 2 if the file cannot be read.

The rules are the same as the ledger writer's own check:
  * lines are split with Python's bytes.splitlines() (a missing final LF is tolerated)
  * each line is canonical JSON: {"entry": {...}, "head": "<sha256>"}, keys sorted,
    no whitespace, non-ASCII escaped; re-encoding the parsed line must reproduce the
    exact bytes
  * head == SHA-256 hex of the canonical JSON of "entry"
  * entry.seq == line number, counting from 0
  * entry.prev == head of the previous line; the first line's prev is 64 zeros
  * line 0 has entry.kind == "genesis"; no later line may have kind "genesis"
  * the file has at least one line

The check proves internal consistency only. It cannot tell whether history was
rewritten and re-chained; compare the latest head and the commit history with a
copy you recorded earlier (see README.md, "Threat model").
"""
import hashlib
import json
import sys

ZERO = "0" * 64


def cj(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("ascii")


def check_chain(lines):
    """Return (ok, detail, entries). lines: list of bytes without line endings."""
    prev = ZERO
    entries = []
    for k, ln in enumerate(lines):
        try:
            j = json.loads(ln)
        except Exception:
            return False, "line %d: not JSON" % k, entries
        if not isinstance(j, dict) or set(j) != {"entry", "head"} or cj(j) != ln:
            return False, "line %d: not canonical ({'entry','head'}, sorted keys, no whitespace)" % k, entries
        e = j["entry"]
        if not isinstance(e, dict):
            return False, "line %d: entry is not an object" % k, entries
        if e.get("seq") != k:
            return False, "line %d: seq is %r, expected %d" % (k, e.get("seq"), k), entries
        if e.get("prev") != prev:
            return False, "line %d: prev does not match the previous head" % k, entries
        if hashlib.sha256(cj(e)).hexdigest() != j["head"]:
            return False, "line %d: head is not SHA-256 of the entry" % k, entries
        if (k == 0) != (e.get("kind") == "genesis"):
            return False, "line %d: genesis must be the first line and only the first line" % k, entries
        prev = j["head"]
        entries.append(e)
    if not entries:
        return False, "empty ledger", entries
    return True, "ok", entries


def main(argv):
    path = argv[1] if len(argv) > 1 else "heads.jsonl"
    if len(argv) > 2:
        print("usage: verify_chain.py [heads.jsonl]")
        return 2
    try:
        with open(path, "rb") as f:
            lines = f.read().splitlines()
    except OSError as x:
        print("FAIL: cannot read %s: %s" % (path, x.strerror))
        return 2
    ok, detail, entries = check_chain(lines)
    if not ok:
        print("FAIL: " + detail)
        return 1
    kinds = {}
    for e in entries:
        kinds[str(e.get("kind"))] = kinds.get(str(e.get("kind")), 0) + 1
    summary = ", ".join("%s=%d" % kv for kv in sorted(kinds.items()))
    print("OK: %d lines (%s); head %s" % (len(entries), summary, json.loads(lines[-1])["head"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
