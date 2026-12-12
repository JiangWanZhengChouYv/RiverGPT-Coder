#!/bin/bash
set -euo pipefail

ROOT="${RIVERGPT_WS:-$(cd "$(dirname "$0")/.." && pwd)}"
export HF_HOME="$ROOT/hf-cache"
mkdir -p "$ROOT/adapters"

cd "$ROOT"
OMP_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false MLX_MEMORY_LIMIT_GB=3.5 \
  nice -n 10 .venv/bin/python scripts/train_limited.py \
  --model mlx-community/Qwen2.5-Coder-1.5B-4bit \
  --train --data "$ROOT/data" \
  --batch-size 1 --max-seq-length 1152 --grad-checkpoint \
  --num-layers 8 --mask-prompt --learning-rate 1e-4 \
  --iters "${ITERS:-100}" --steps-per-report 10 --save-every 50 \
  --adapter-path "$ROOT/adapters/rivergpt-coder-1.5b" --seed 42
