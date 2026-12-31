"""Restore FREEFALL from verified GitHub release assets. Python 3.11+."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import urllib.request
import zipfile

BASE = "https://github.com/RezAIT00/agent-demos/releases/download/freefall/"
INDEX = Path(__file__).with_name("archives.json")
SHOTS = ("part1a", "part2", "part3", "spark", "part4")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def fetch(folder, name, expected):
    target = folder / name
    if not target.exists():
        print("Downloading", name, flush=True)
        with tempfile.NamedTemporaryFile(dir=folder, delete=False) as tmp:
            partial = Path(tmp.name)
            try:
                with urllib.request.urlopen(BASE + name, timeout=180) as src:
                    shutil.copyfileobj(src, tmp, 1024 * 1024)
            except Exception:
                tmp.close()
                partial.unlink()
                raise
        if digest(partial) != expected:
            partial.unlink()
            raise ValueError(f"Checksum mismatch for {name}")
        partial.replace(target)
    elif digest(target) != expected:
        raise ValueError(f"Checksum mismatch for {target}. Move it aside and retry.")
    return target


def restore(args):
    root, cache = args.destination.resolve(), args.cache.resolve()
    cache.mkdir(parents=True, exist_ok=True)
    root.mkdir(parents=True, exist_ok=True)
    hashes = json.loads(INDEX.read_text(encoding="utf8"))
    manifest = "FREEFALL-files.json"
    data = json.loads(fetch(cache, manifest, hashes[manifest]).read_text(encoding="utf8"))
    selected = {}
    for sha, (size, paths) in data.items():
        wanted = paths if args.full else [
            p for p in paths if p.startswith(tuple(f"frozen/{s}/" for s in SHOTS))
            or p in ("BRIEF.md", "CONTRACT.md", "DEADLINE.txt")]
        if wanted:
            selected[paths[0]] = (sha, wanted)
    count = 0
    for name, checksum in sorted(hashes.items()):
        if not name.endswith(".zip") or (not args.full and "-Production-" not in name):
            continue
        print("Checking", name, flush=True)
        with zipfile.ZipFile(fetch(cache, name, checksum)) as archive:
            for entry in archive.namelist():
                sha, targets = selected.pop(entry)
                first = None
                for relative in targets:
                    target = (root / relative).resolve()
                    if not target.is_relative_to(root):
                        raise ValueError(relative)
                    target.parent.mkdir(parents=True, exist_ok=True)
                    if target.exists():
                        if digest(target) != sha:
                            raise FileExistsError(f"Existing file differs: {target}")
                    else:
                        with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as tmp:
                            partial = Path(tmp.name)
                            with (first.open("rb") if first else archive.open(entry)) as src:
                                shutil.copyfileobj(src, tmp, 1024 * 1024)
                        if digest(partial) != sha:
                            partial.unlink()
                            raise ValueError(relative)
                        partial.replace(target)
                    first = target
                    count += 1
    if selected:
        raise ValueError(f"Missing {len(selected)} archived entries")
    print(f"Verified {count} files in {root}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--cache", type=Path, default=Path("freefall-downloads"))
    parser.add_argument("--full", action="store_true", help="Restore all production and working files")
    restore(parser.parse_args())
