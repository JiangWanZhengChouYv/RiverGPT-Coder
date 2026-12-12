# Training recipes

Base model: `mlx-community/Qwen2.5-Coder-1.5B-4bit`

## Selected checkpoint (v3)

Starting point: the two-repository pilot adapter (`pilotpad`).

| Setting | Value |
|---|---|
| Data | `data_core` (TheAlgorithms, kactl, code-library) |
| Train / valid | 2,139 / 361 |
| Fine-tuning | LoRA, rank 8, 8 layers |
| Batch size | 1 |
| Max sequence length | 1,400 |
| Gradient checkpointing | on |
| Mask prompt | on |
| Optimizer | Adam |
| Learning rate | 1e-5 |
| Iters | 100 |
| Save every | 50 |
| Seed | 42 |
| Memory limit | 3.5 GB (`train_limited.py`) |

Build the core data:

```bash
RIVERGPT_WS="$PWD" RIVERGPT_MAIN_ONLY=1 \
  RIVERGPT_SOURCES="TheAlgorithms-C-Plus-Plus,kactl,code-library" \
  RIVERGPT_DATA=data_core .venv/bin/python scripts/prepare_data.py
```

Run:

```bash
RIVERGPT_WS="$PWD" .venv/bin/python scripts/train_limited.py \
  --model mlx-community/Qwen2.5-Coder-1.5B-4bit \
  --train --data data_core \
  --batch-size 1 --max-seq-length 1400 --grad-checkpoint \
  --num-layers 8 --mask-prompt --learning-rate 1e-5 --optimizer adam \
  --resume-adapter-file adapters/pilotpad/adapters.safetensors \
  --iters 100 --steps-per-report 10 --save-every 50 \
  --adapter-path adapters/rivergpt-coder-1.5b --seed 42
```

## Other datasets

Complete programs (files containing `int main` / `signed main`):

```bash
RIVERGPT_WS="$PWD" RIVERGPT_MAIN_ONLY=1 \
  RIVERGPT_SOURCES="TheAlgorithms-C-Plus-Plus,afrozchakure-Competitive-Programming-Solutions,SH-anonta-Competitive-Programming-Solutions,ks-iitjmu-MyCSES,sobhanbera-algorithms,deveshsangwan-Coding-Ninjas-Competitive-Programming,derekxu16-competitive-programming-solutions,omonimus1-competitive-programming,code-library" \
  RIVERGPT_DATA=data_programs .venv/bin/python scripts/prepare_data.py
```

`RIVERGPT_MAIN_ONLY=1` keeps only complete programs, and `RIVERGPT_SOURCES` is a comma-separated whitelist of directory names. `RIVERGPT_DATA` selects the output directory.

## Evaluation

```bash
RIVERGPT_WS="$PWD" .venv/bin/python scripts/eval_pilot.py \
  --data data_programs/test.jsonl \
  --adapter adapters/rivergpt-coder-1.5b \
  --out results/eval.json --limit 30 --max-tokens 64
```

Omit `--adapter` to evaluate the base model.
