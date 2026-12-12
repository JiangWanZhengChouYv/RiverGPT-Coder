# Pilot configuration

Base model: `mlx-community/Qwen2.5-Coder-1.5B-4bit`

| Setting | Value |
|---|---|
| Fine-tuning | LoRA |
| LoRA layers | 8 |
| LoRA rank | 8 |
| Trainable parameters | 2.64M (0.171%) |
| Batch size | 1 |
| Max sequence length | 1,152 |
| Gradient checkpointing | on |
| Mask prompt | on |
| Learning rate | 1e-4 |
| Iters | 100 |
| Save every | 50 |
| Seed | 42 |
| Optimizer | Adam (mlx-lm default) |
| Memory limit | 3.5 GB (`train_limited.py`) |

Exact command:

```bash
RIVERGPT_WS="$PWD" ITERS=100 bash scripts/train_pilot.sh
```

The dataset uses `<|fim_prefix|>`, `<|fim_suffix|>`, `<|fim_middle|>` and ends the completion with `<|fim_pad|>`.
