# Rank 16 capacity experiment

This experiment tested whether more LoRA capacity could absorb the larger mixed dataset without the regressions seen in `prog` and `mix`.

| Setting | Value |
|---|---|
| Data | `data_mix` (core + programs 50/50) |
| Train / valid | 5,139 / 1,074 |
| Fine-tuning | LoRA, rank 16, 16 layers |
| Trainable parameters | 10.55M (0.684%) |
| Batch size | 1 |
| Max sequence length | 1,400 |
| Gradient checkpointing | on |
| Mask prompt | on |
| Optimizer | Adam |
| Learning rate | 3e-5 |
| Iters | 200 |
| Save every | 50 |
| Seed | 42 |
| Memory limit | 3.8 GB |

Result:

- Validation loss: 4.668 → 0.456 at 100 steps, 0.524 at 200 steps.
- Fixed test set: 0.486.
- Complete-program test set: 0.556.
- Peak MLX memory: 2.53 GB; peak CPU: 53.1%.

The 100-step checkpoint was evaluated and still scored below v3 (0.662 / 0.608). This experiment is not selected; v3 remains the model of record.
