#!/usr/bin/env python3
"""Private gallery: verify VM assets and stage one exact file for transfer."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys
from holderlin import atomic_write, dump

HERE = Path(__file__).resolve().parent
RELEASE_STATES = {"finished", "review", "in_production", "planned"}
PHOTO_STATES = {"unverified", "not_imported", "imported_verified", "not_applicable"}
SHA = re.compile(r"[a-f0-9]{64}")


def fingerprint(path):
    hasher = hashlib.sha256()
    size = 0
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            hasher.update(chunk)
            size += len(chunk)
    return {"bytes": size, "sha256": hasher.hexdigest()}


def read_gallery(root):
    data = json.loads((root / "gallery.json").read_text(encoding="utf-8"))
    rows = {}
    for item in data["videos"]:
        k = item["id"]
        if k in rows or item["production"] not in RELEASE_STATES or item["apple_photos"] not in PHOTO_STATES:
            raise ValueError(f"invalid or duplicate gallery row {k}")
        if item["apple_photos"] == "imported_verified" and not item.get("apple_photos_receipt"):
            raise ValueError(f"missing import receipt for {k}")
        for asset in item["assets"]:
            if "sha256" in asset and (not SHA.fullmatch(asset["sha256"]) or asset["bytes"] <= 0):
                raise ValueError(f"invalid fingerprint in {k}")
        rows[k] = item
    return rows


def locate(root, asset):
    sources = json.loads((root / "gallery-local.json").read_text(encoding="utf-8"))
    keys = asset["id"]
    if keys not in sources:
        raise ValueError(f"{keys} has no local path mapping on this host")
    p = Path(sources[keys]).resolve(strict=True)
    if not p.is_file():
        raise ValueError(f"{keys} is not a regular file")
    observed = fingerprint(p)
    if observed != {k: asset[k] for k in ("bytes", "sha256")}:
        raise ValueError(f"byte count or checksum differs for {keys}; export stopped")
    return p


def stage(root, item, asset, dest):
    origin = locate(root, asset)
    dest.mkdir(mode=0o700, parents=True, exist_ok=True)
    output = dest / origin.name
    receipt = dest / f"{asset['id']}.transfer.json"
    if output.exists() or receipt.exists():
        raise FileExistsError("file or receipt already exists; use a new transfer folder")
    with origin.open("rb") as inp, output.open("xb") as out:
        shutil.copyfileobj(inp, out)
        out.flush()
    observed = fingerprint(output)
    if observed["sha256"] != asset["sha256"] or observed["bytes"] != asset["bytes"]:
        output.unlink()
        raise ValueError("staged checksum mismatch")
    result = {
        "gallery_id": item["id"], "asset_id": asset["id"], "file": output.name,
        "status": "staged_verified_not_imported", **observed,
    }
    atomic_write(receipt, dump(result))
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, default=HERE)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    sub.add_parser("check")
    verify = sub.add_parser("verify-local")
    verify.add_argument("asset_id")
    export = sub.add_parser("stage")
    export.add_argument("asset_id")
    export.add_argument("--directory", required=True, type=Path)
    args = p.parse_args()
    try:
        rows = read_gallery(args.root)
        if args.cmd == "list":
            for item in rows.values():
                print(f"{item['id']}: {item['production']} | Photos: {item['apple_photos']} | {item['title']}")
        if args.cmd == "check":
            print(dump({"valid": True, "video_records": len(rows),
                        "photos_verified": sum(x["apple_photos"] == "imported_verified" for x in rows.values())}), end="")
        if args.cmd in ("verify-local", "stage"):
            pairs = [(row, a) for row in rows.values() for a in row["assets"] if a["id"] == args.asset_id]
            if len(pairs) != 1:
                raise ValueError("unknown or non-unique asset ID")
            item, asset = pairs[0]
            if args.cmd == "verify-local":
                print(dump({"id": asset["id"], **fingerprint(locate(args.root, asset))}), end="")
            else:
                print(dump(stage(args.root, item, asset, args.directory)), end="")
        return 0
    except (OSError, ValueError, KeyError) as exc:
        print(f"Gallery: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
