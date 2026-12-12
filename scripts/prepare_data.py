#!/usr/bin/env python3
"""Build a small C++ FIM dataset from two permissively licensed repositories."""
import hashlib
import json
import os
import random
from pathlib import Path

WANTED = {".cpp", ".cc", ".cxx", ".hpp", ".h"}
SEED = 20261212
MIN_FILE = 200
MAX_FILE = 20_000
PREFIX_CHARS = 1_600
SUFFIX_CHARS = 900
MIDDLE_CHARS = 160
PER_FILE = 5
MAX_TRAIN = 1_200

WS = Path(os.environ.get("RIVERGPT_WS", Path(__file__).resolve().parent.parent))
REPOS = [
    WS / "repos/TheAlgorithms-C-Plus-Plus",
    WS / "repos/kactl",
    WS / "repos/code-library",
    WS / "repos/cp-notebook",
    WS / "repos/cp-book",
    WS / "repos/library",
]
OUT = WS / "data"


def source_files():
    for repo in REPOS:
        for path in repo.rglob("*"):
            if path.suffix.lower() not in WANTED:
                continue
            lowered = [part.lower() for part in path.parts]
            if any(part in {".git", "test", "stress-tests", "tests"} for part in lowered):
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            if not (MIN_FILE <= len(text) <= MAX_FILE):
                continue
            if "\x00" in text or "```" in text:
                continue
            yield path, text


def line_starts(text):
    starts = [0]
    for index, character in enumerate(text):
        if character == "\n":
            starts.append(index + 1)
    return starts


def examples_for(text, rng):
    starts = line_starts(text)
    candidates = []
    for index in range(2, len(starts) - 2):
        start = starts[index]
        end = starts[index + 1] if index + 1 < len(starts) else len(text)
        line = text[start:end].strip()
        if len(line) < 8:
            continue
        if line.startswith(("//", "/*", "*")):
            continue
        candidates.append(start)
    rng.shuffle(candidates)
    examples = []
    for start in candidates[:PER_FILE]:
        prefix = text[max(0, start - PREFIX_CHARS):start]
        suffix = text[start:start + SUFFIX_CHARS]
        newline = suffix.find("\n")
        middle = suffix[:newline + 1] if 0 <= newline < MIDDLE_CHARS else suffix[:MIDDLE_CHARS]
        if len(middle.strip()) < 4:
            continue
        examples.append({
            "prompt": "<|fim_prefix|>" + prefix + "<|fim_suffix|>" + suffix + "<|fim_middle|>",
            "completion": middle + "<|fim_pad|>",
        })
    return examples


def main():
    rng = random.Random(SEED)
    unique = []
    seen = set()
    for path, text in source_files():
        digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
        if digest in seen:
            continue
        seen.add(digest)
        unique.append((path, text))

    rng.shuffle(unique)
    test_count = max(5, len(unique) // 20)
    valid_count = max(5, len(unique) // 20)
    parts = {
        "test": unique[:test_count],
        "valid": unique[test_count:test_count + valid_count],
        "train": unique[test_count + valid_count:],
    }

    data = {}
    for name, files in parts.items():
        rows = []
        for _, text in files:
            rows.extend(examples_for(text, rng))
        rng.shuffle(rows)
        if name == "train":
            rows = rows[:MAX_TRAIN]
        data[name] = rows

    OUT.mkdir(parents=True, exist_ok=True)
    for name, rows in data.items():
        with (OUT / f"{name}.jsonl").open("w", encoding="utf-8") as handle:
            for row in rows:
                handle.write(json.dumps(row, ensure_ascii=False) + "\n")

    manifest = {
        "seed": SEED,
        "repos": [str(repo) for repo in REPOS],
        "licenses": {
            "TheAlgorithms/C-Plus-Plus": "MIT",
            "kth-competitive-programming/kactl": "CC0-1.0",
        },
        "unique_files": len(unique),
        "examples": {name: len(rows) for name, rows in data.items()},
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
