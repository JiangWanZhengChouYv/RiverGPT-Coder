#!/usr/bin/env python3
"""Compare base and LoRA continuations on held-out FIM prompts."""
import argparse
import difflib
import json
import os
import sys
from pathlib import Path

import mlx.core as mx
from mlx_lm import generate, load
from mlx_lm.sample_utils import make_sampler

WS = Path(os.environ.get("RIVERGPT_WS", Path(__file__).resolve().parent.parent))
MODEL = "mlx-community/Qwen2.5-Coder-1.5B-4bit"
DATA = WS / "data/test.jsonl"

parser = argparse.ArgumentParser()
parser.add_argument("--model", default=MODEL)
parser.add_argument("--adapter", default=None)
parser.add_argument("--out", required=True)
parser.add_argument("--data", default=str(DATA))
parser.add_argument("--limit", type=int, default=20)
parser.add_argument("--max-tokens", type=int, default=64)
args = parser.parse_args()

mx.set_memory_limit(3_500 * 1024 * 1024)
mx.set_cache_limit(256 * 1024 * 1024)
mx.reset_peak_memory()

rows = [json.loads(line) for line in Path(args.data).open(encoding="utf-8")][: args.limit]
model, tokenizer = load(args.model, adapter_path=args.adapter)
sampler = make_sampler(temp=0.0, top_p=1.0)

results = []
for index, row in enumerate(rows):
    prompt = row["prompt"]
    expected = row["completion"].replace("<|endoftext|>", "").strip()
    output = generate(model, tokenizer, prompt=prompt, max_tokens=args.max_tokens,
                      sampler=sampler, verbose=False)
    for marker in ("<|fim_pad|>", "<|endoftext|>", "<|fim_prefix|>",
                   "<|fim_suffix|>", "<|fim_middle|>"):
        output = output.split(marker)[0]
    output = output.strip()
    ratio = difflib.SequenceMatcher(None, expected, output).ratio()
    results.append({
        "index": index,
        "expected": expected,
        "output": output,
        "ratio": ratio,
        "double_semicolon": output.count(";;"),
    })
    print(f"{index:02d} ratio={ratio:.2f} ;;={output.count(';;')} out={output[:80]!r}")

mean = sum(item["ratio"] for item in results) / len(results)
exact = sum(1 for item in results if item["output"] == item["expected"])
double = sum(item["double_semicolon"] for item in results)
summary = {
    "model": args.model,
    "adapter": args.adapter,
    "examples": len(results),
    "mean_ratio": mean,
    "exact": exact,
    "double_semicolons": double,
    "peak_gb": mx.get_peak_memory() / 1024**3,
    "results": results,
}
Path(args.out).write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps({k: v for k, v in summary.items() if k != "results"}, indent=2))
