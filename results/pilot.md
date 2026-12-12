# Experiment log

All runs use `mlx-community/Qwen2.5-Coder-1.5B-4bit`, LoRA rank 8 on 8 layers, batch 1, gradient checkpointing, mask-prompt, seed 42, and a 3.5 GB MLX memory ceiling.

## Data variants

| Dataset | Sources | Train | Valid | Test |
|---|---|---:|---:|---:|
| core | TheAlgorithms, kactl, code-library | 2,139 | 361 | — |
| programs | 9 complete-program repositories | 6,000 | 713 | 710 |
| mix | 50% core + 50% programs | 5,139 | 1,074 | 710 |
| fixed eval | full six-repository split | — | — | 1,299 |

Evaluation uses the first 30 prompts of each test set, greedy decoding (temperature 0, max 64 tokens), padding tokens stripped.

## Runs

| Run | Data | Iters | Terminator | Val loss | Fixed | Programs | Peak MLX | Peak CPU | Verdict |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| pilot | 2 repos, 1,200 | 20 | endoftext | 3.507 → 1.100 | — | — | 2.34 GB | — | smoke test |
| pilotpad | 2 repos, 1,200 | 100 | fim_pad | 3.764 → 0.771 | 0.578 | — | 2.38 GB | 60.5% | first usable adapter |
| long | 6 repos, 6,000 | 500 | fim_pad | NaN after ~350 | — | — | 2.43 GB | 63.8% | invalid |
| v2 | 6 repos, 6,000 | 100 | fim_pad | 0.593 → 0.519 | 0.245 | — | 2.35 GB | 62.7% | pad collapse |
| **v3** | **core, 2,139** | **100** | **fim_pad** | **0.678 → 0.539** | **0.662** | **0.608** | **2.35 GB** | **59.3%** | **selected** |
| v4 | core, 2,139 | 200 | fim_pad | 0.558 → 0.536 | 0.610–0.655 | — | 2.44 GB | 78.8% | slight regression |
| prog | programs, 6,000 | 100 | fim_pad | 0.761 → 0.539 | 0.587 | 0.509 | 2.35 GB | 67.0% | regression |
| mix | mix, 5,139 | 100 | fim_pad | 0.656 → 0.446 | 0.603 | 0.546 | 2.34 GB | 63.2% | regression |
| rank16 | mix, 5,139 | 100 | fim_pad | 4.668 → 0.456 | 0.486 | 0.556 | 2.53 GB | 53.1% | capacity did not help |
| 0.5B | core, 2,139 | 200 | fim_pad | 4.270 → 0.629 | 0.547 | 0.455 | 1.98 GB | 87.4% | light option, below 1.5B |

Base model: 0.140 on the fixed set, 0.123 on the program set.

## What went wrong

- **NaN.** The 500-step run at learning rate 1e-4 hit NaN around iteration 350, right after a 1,211-token sample was truncated to 1,152. Lowering the learning rate to 1e-5 and raising the sequence limit to 1,400 removed the instability.
- **Pad collapse.** Continuing from the pilot adapter on six repositories at 2e-5 made the model emit `<|fim_pad|>` immediately for most prompts: fixed-set similarity dropped to 0.245, and many outputs were empty.
- **Distribution shift.** Training on complete-program repositories (`prog`) or a 50/50 replay mix (`mix`) lowered both metrics relative to v3. More data did not help under the current rank-8 / 8-layer capacity.
- **Capacity is not the bottleneck.** A from-scratch rank-16 / 16-layer adapter (10.55M trainable parameters) on the mix data reached 0.456 validation loss at 100 steps but still scored below v3 on both test sets (0.486 fixed, 0.556 programs). Its 200-step checkpoint was worse (validation 0.524), so the 100-step one was evaluated.
- **0.5B is a speed option, not a quality replacement.** Qwen2.5-Coder-0.5B-4bit with a rank-8 / 8-layer adapter, 200 steps on the core data, improved from 0.298 to 0.547 on the fixed set and from 0.156 to 0.455 on the program set. It trains in 1.98GB peak memory and generates in about 1.06GB, but remains clearly below the 1.5B model.

## Next steps

1. Improve data curation and filtering rather than adding capacity: drop noisy lines, balance by repository, and test a smaller, higher-quality curriculum.
2. Build a larger, domain-matched evaluation set; 30 examples are noisy.
3. Add syntax validation: compile the combined prefix/middle/suffix with `clang++ -fsyntax-only`, and check symbols with clangd.
4. Convert the selected adapter to GGUF and test it through Ollama in `RideCpp-Test`.
5. Publish the adapter to Hugging Face once an account is available.
