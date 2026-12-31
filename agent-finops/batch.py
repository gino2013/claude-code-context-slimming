"""Incremental, offline example. Run from the project directory."""
import argparse
import hashlib
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

VERSION = "1"


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def save(path, text):
    with NamedTemporaryFile("w", dir=path.parent, delete=False, encoding="utf-8") as temp:
        temp.write(text)
    os.replace(temp.name, path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()
    if args.limit is not None and args.limit < 1:
        parser.error("--limit must be positive")
    source = json.loads(Path("items.json").read_text(encoding="utf-8"))
    folder = Path("out")
    manifest = folder / "manifest.json"
    state = json.loads(manifest.read_text(encoding="utf-8")) if manifest.exists() else {}
    done = skipped = 0
    for key, text in source.items():
        if not key.isalnum():
            raise ValueError("Use alphanumeric item IDs")
        target = folder / f"{key}.txt"
        fingerprint = digest(VERSION + "\0" + text)
        record = state.get(key, {})
        if record.get("input") == fingerprint and target.is_file():
            if record.get("output") == digest(target.read_text(encoding="utf-8")):
                skipped += 1
                continue
        if args.dry_run or (args.limit is not None and done >= args.limit):
            continue
        folder.mkdir(exist_ok=True)
        result = " ".join(text.split()) + "\n"
        save(target, result)
        state[key] = {"input": fingerprint, "output": digest(result)}
        save(manifest, json.dumps(state, indent=2))
        done += 1
    print(f"完成 {done}，跳過 {skipped}，待處理 {len(source) - done - skipped}")


if __name__ == "__main__":
    main()
