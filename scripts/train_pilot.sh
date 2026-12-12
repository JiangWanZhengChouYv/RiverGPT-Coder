#!/bin/bash
set -euo pipefail

ROOT="${RIVERGPT_WS:-$(cd "$(dirname "$0")/.." && pwd)}"
DATA="${DATA:-$ROOT/data}"
ADAPTER="${ADAPTER:-$ROOT/adapters/rivergpt-coder-1.5b}"
LR="${LR:-1e-5}"
OPTIMIZER="${OPTIMIZER:-adam}"
MAX_SEQ="${MAX_SEQ:-1400}"
export HF_HOME="$ROOT/hf-cache"
mkdir -p "$ROOT/adapters" "$(dirname "$ADAPTER")"

resume=()
if [ -n "${RESUME_ADAPTER:-}" ]; then
  resume=(--resume-adapter-file "$RESUME_ADAPTER")
fi

cd "$ROOT"
OMP_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false MLX_MEMORY_LIMIT_GB=3.5 \
  nice -n 10 .venv/bin/python scripts/train_limited.py \
  --model mlx-community/Qwen2.5-Coder-1.5B-4bit \
  --train --data "$DATA" \
  --batch-size 1 --max-seq-length "$MAX_SEQ" --grad-checkpoint \
  --num-layers 8 --mask-prompt --learning-rate "$LR" --optimizer "$OPTIMIZER" \
  "${resume[@]}" \
  --iters "${ITERS:-100}" --steps-per-report 10 --save-every 50 \
  --adapter-path "$ADAPTER" --seed 42
