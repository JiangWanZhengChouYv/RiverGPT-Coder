---
language:
  - en
  - zh
license: apache-2.0
base_model: Qwen/Qwen2.5-Coder-1.5B
tags:
  - code
  - cpp
  - fill-in-the-middle
  - lora
  - mlx
library_name: transformers
pipeline_tag: text-generation
---

# RiverGPT-Coder:1.5b

RiverGPT-Coder:1.5b is a research pilot of a local fill-in-the-middle (FIM) C++ completion model, fine-tuned from `Qwen/Qwen2.5-Coder-1.5B` for [RideCPP](https://github.com/JiangWanZhengChouYv/RideCPP).

This repository contains the merged bf16 model: the selected MLX LoRA adapter was fused into the base model and exported as standard Hugging Face safetensors. The MLX adapter is published separately. The GitHub repository has the training and evaluation code.

- GitHub: https://github.com/JiangWanZhengChouYv/RiverGPT-Coder
- Hugging Face: https://huggingface.co/MarkZhang0520/RiverGPT-Coder-1.5B
- MLX LoRA: https://huggingface.co/MarkZhang0520/RiverGPT-Coder-1.5B-LoRA

## Model details

- Base model: Qwen2.5-Coder-1.5B (Apache-2.0)
- Fine-tuning: MLX QLoRA, 4-bit base, LoRA rank 8 on 8 layers
- Trainable parameters: 2.64M (0.171% of the model)
- Objective: fill-in-the-middle with `<|fim_prefix|>`, `<|fim_suffix|>`, `<|fim_middle|>`, `<|fim_pad|>`
- Training context: at most 1,400 tokens; inference context in RideCPP is 1,600 characters before the caret and 900 after
- Best checkpoint: `v3`, continued from the two-repository pilot adapter for 100 steps on the core dataset
- Ollama name: `rivergpt-coder:1.5b`
- GGUF Q4_K_M: [1.5B](https://huggingface.co/MarkZhang0520/RiverGPT-Coder-1.5B-GGUF) · [0.5B](https://huggingface.co/MarkZhang0520/RiverGPT-Coder-0.5B-GGUF)
- Repository files: `model.safetensors` (bf16, ~2.9 GB), `config.json`, tokenizer files, `chat_template.jinja`

## Training data

The best checkpoint uses the core dataset: 2,139 training and 361 validation FIM examples from three permissively licensed repositories:

- TheAlgorithms/C-Plus-Plus (MIT)
- kth-competitive-programming/kactl (CC0-1.0)
- ShahjalalShohag/code-library (MIT)

The repository also contains scripts for a larger complete-program dataset and a 50/50 replay mix; those experiments degraded generation quality under the current LoRA capacity, so they were not selected. No source files, datasets, or adapter weights are included in the GitHub repository.

## Evaluation

Thirty held-out prompts per test set, greedy decoding (temperature 0, max 64 tokens), padding tokens stripped. Similarity is `difflib.SequenceMatcher` between the expected line and the generated line.

| Test set | Base | RiverGPT-Coder v3 |
|---|---:|---:|
| Fixed mixed-code set | 0.140 | **0.662** |
| Complete-program set | 0.123 | **0.608** |

Exact line match was 0/30 in both cases; `;;` never appeared. The evaluation is a small pilot, not a benchmark.

## Intended use

- Local, offline C++ completion in RideCPP.
- Single-file algorithm and coursework code.
- Experiments with FIM prompts and LoRA adapters on Apple Silicon.

## Limitations

- Small pilot: 100 training steps on 2,139 examples; expect overfitting.
- C++ only.
- Semantic correctness is not guaranteed; the model can choose the wrong variable or repeat a statement.
- Not project-aware: no cross-file retrieval or type checking at generation time.
- No clangd validation yet.
- The model is not a substitute for compiling or reviewing the code.

## Environmental impact

Trained locally on an Apple M5 Pro with 24 GB unified memory. The selected run used 2.35 GB peak MLX memory, 1.11 GB process RSS, 59.3% peak CPU and 1.6 GB of workspace disk. Energy use was not measured.

## License

The base model is Apache-2.0. The adapter is intended to be released under Apache-2.0. Training data licenses are listed in the GitHub repository's `DATA_LICENSES.md`.
