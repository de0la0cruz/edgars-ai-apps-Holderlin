#!/usr/bin/env python3
"""Private local lifecycle journal; no networking and no transcript intake."""
import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import fcntl
import hashlib
import hmac
import json
import os
from pathlib import Path
import re
import secrets
import stat
import sys

HERE = Path(__file__).resolve().parent
EVENT_FORMAT = "holderlin-event-v1"
ANCHOR_FORMAT = "holderlin-anchor-v1"
ZERO = "0" * 64
LANES = frozenset(range(1, 8))
STATES = frozenset(("prepared", "active", "blocked", "review", "verified", "stopped"))
HEX64 = re.compile(r"[a-f0-9]{64}\Z")
HEX32 = re.compile(r"[a-f0-9]{32}\Z")
UTC = re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ\Z")
FIELDS = frozenset(("schema", "seq", "at", "lane", "state", "prev", "nonce", "digest"))
MAX_LINE = 4096
MAX_ROWS = 50000


def encode(record):
    return json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("ascii")


def unique_members(pairs):
    record = {}
    for k, v in pairs:
        if k in record:
            raise ValueError("duplicate JSON member")
        record[k] = v
    return record


def decode(raw):
    return json.loads(raw, object_pairs_hook=unique_members)


def digest(record):
    hashed = {k: v for k, v in record.items() if k != "digest"}
    return hashlib.sha256(EVENT_FORMAT.encode() + b"\x00" + encode(hashed)).hexdigest()


def is_hex(value, pattern):
    return isinstance(value, str) and pattern.fullmatch(value) is not None


def paired(lane, state):
    return type(lane) is int and lane in LANES and isinstance(state, str) and state in STATES


def validate(row, seq, prev):
    if not isinstance(row, dict) or set(row) != FIELDS or row["schema"] != EVENT_FORMAT:
        raise ValueError(f"invalid event schema at line {seq}")
    if type(row["seq"]) is not int or row["seq"] != seq or row["prev"] != prev:
        raise ValueError(f"sequence or parent mismatch at line {seq}")
    if not paired(row["lane"], row["state"]) or not is_hex(row["nonce"], HEX32):
        raise ValueError(f"invalid lane, state, or nonce at line {seq}")
    if not isinstance(row["at"], str) or not UTC.fullmatch(row["at"]):
        raise ValueError(f"invalid timestamp at line {seq}")
    datetime.strptime(row["at"], "%Y-%m-%dT%H:%M:%SZ")
    if not is_hex(row["digest"], HEX64) or not hmac.compare_digest(row["digest"], digest(row)):
        raise ValueError(f"hash mismatch at line {seq}")


def records(file):
    file.seek(0)
    out = []
    prev = ZERO
    while raw := file.readline(MAX_LINE + 1):
        n = len(out) + 1
        if len(raw) > MAX_LINE or not raw.endswith(b"\n") or n > MAX_ROWS:
            raise ValueError(f"oversized, partial, or excess event row at line {n}")
        try:
            row = decode(raw)
            validate(row, n, prev)
            if raw != encode(row) + b"\n":
                raise ValueError(f"noncanonical event encoding at line {n}")
        except (ValueError, UnicodeError, TypeError) as e:
            # Redact error details: a corrupt file may contain arbitrary private content.
            raise ValueError(f"journal failed validation at line {n}") from e
        out.append(row)
        prev = row["digest"]
    return out


@contextmanager
def journal(path, write=False):
    if write:
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    try:
        access = os.O_RDWR | os.O_APPEND | os.O_CREAT if write else os.O_RDONLY
        fd = os.open(path, access | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
    except FileNotFoundError:
        if write:
            raise
        yield None
        return
    with os.fdopen(fd, "a+b" if write else "rb") as f:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
            raise PermissionError("journal must be a private, owner-controlled regular file")
        fcntl.flock(fd, fcntl.LOCK_EX if write else fcntl.LOCK_SH)
        try:
            yield f
        finally:
            fcntl.flock(fd, fcntl.LOCK_UN)


def read(path):
    with journal(path) as file:
        return records(file) if file is not None else []


def append(path, lane, state):
    if not paired(lane, state):
        raise ValueError("only numbered lanes and listed states may be recorded")
    with journal(path, True) as out:
        rows = records(out)
        if len(rows) >= MAX_ROWS:
            raise ValueError("journal row limit reached; archive before further use")
        previous = next((r for r in reversed(rows) if r["lane"] == lane), None)
        if previous and previous["state"] == state:
            return {**previous, "added": False}
        row = {
            "schema": EVENT_FORMAT,
            "seq": len(rows) + 1,
            "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "lane": lane,
            "state": state,
            "prev": rows[-1]["digest"] if rows else ZERO,
            "nonce": secrets.token_hex(16),
        }
        row["digest"] = digest(row)
        out.write(encode(row) + b"\n")
        out.flush()
        os.fsync(out.fileno())
        return {**row, "added": True}


def anchor(rows, height=None):
    if not rows:
        raise ValueError("no events to anchor")
    height = len(rows) if height is None else height
    if type(height) is not int or not 1 <= height <= len(rows):
        raise ValueError("anchor height is outside the verified local history")
    return {"schema": ANCHOR_FORMAT, "height": height, "head_sha256": rows[height-1]["digest"]}


def verify_anchor(rows, claim):
    if not isinstance(claim, dict) or set(claim) != {"schema", "height", "head_sha256"}:
        raise ValueError("anchor must contain only schema, height and head hash")
    if claim["schema"] != ANCHOR_FORMAT or not is_hex(claim["head_sha256"], HEX64):
        raise ValueError("invalid anchor format")
    expected = anchor(rows, claim["height"])
    return hmac.compare_digest(expected["head_sha256"], claim["head_sha256"])


def projection(rows):
    public_fields = ("seq", "at", "lane", "state")
    last = {}
    for row in rows:
        last[row["lane"]] = {key: row[key] for key in public_fields}
    return {"type": "local_snapshot", "live": False, "ledger": "single_host_hash_chain",
            "last_event_at": rows[-1]["at"] if rows else None,
            "lanes": [last[lane] for lane in sorted(last)]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", type=Path, default=HERE / "events-private" / "updates.jsonl")
    sub = parser.add_subparsers(dest="cmd", required=True)
    item = sub.add_parser("record")
    item.add_argument("lane", type=int, choices=sorted(LANES))
    item.add_argument("state", choices=sorted(STATES))
    sub.add_parser("verify")
    sub.add_parser("snapshot")
    export = sub.add_parser("anchor")
    export.add_argument("--height", type=int)
    check = sub.add_parser("verify-anchor")
    check.add_argument("anchor_file", type=Path)
    args = parser.parse_args()
    try:
        if args.cmd == "record":
            result = append(args.file, args.lane, args.state)
            output = {k: result[k] for k in ("seq", "at", "lane", "state", "digest", "added")}
        else:
            rows = read(args.file)
            if args.cmd == "verify":
                output = {"valid": True, "rows": len(rows), "latest": anchor(rows) if rows else None}
            elif args.cmd == "snapshot":
                output = projection(rows)
            elif args.cmd == "anchor":
                output = anchor(rows, args.height)
            else:
                with args.anchor_file.open("rb") as saved:
                    raw = saved.read(MAX_LINE + 1)
                if len(raw) > MAX_LINE:
                    raise ValueError("anchor file exceeds size limit")
                if not verify_anchor(rows, decode(raw)):
                    raise ValueError("anchor does not match the verified local history")
                output = {"valid": True, "scope": "local_prefix_matches_supplied_anchor"}
        print(json.dumps(output, ensure_ascii=True, sort_keys=True))
        return 0
    except (OSError, ValueError, TypeError) as err:
        print(f"Event log: {err}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
