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
library_name: mlx
---

# RiverGPT-Coder:1.5b

RiverGPT-Coder:1.5b is a research pilot of a local fill-in-the-middle (FIM) C++ completion model, fine-tuned from `Qwen/Qwen2.5-Coder-1.5B` for [RideCPP](https://github.com/JiangWanZhengChouYv/RideCPP).

The adapter weights are not published yet. This card documents the training setup and the pilot evaluation so the result can be reproduced.

## Model details

- Base model: Qwen2.5-Coder-1.5B (Apache-2.0)
- Fine-tuning: MLX QLoRA, 4-bit base, LoRA rank 8 on 8 layers
- Trainable parameters: 2.64M (0.171% of the model)
- Objective: fill-in-the-middle with `<|fim_prefix|>`, `<|fim_suffix|>`, `<|fim_middle|>`, `<|fim_pad|>`
- Training context: at most 1,152 tokens; inference context in RideCPP is 1,600 characters before the caret and 900 after
- Ollama name: `rivergpt-coder:1.5b` (planned)

## Training data

The pilot used 530 deduplicated C++ files from two permissively licensed repositories:

- TheAlgorithms/C-Plus-Plus (MIT)
- kth-competitive-programming/kactl (CC0-1.0)

It produced 1,200 training, 125 validation and 130 test FIM examples. The split is by file, so the test set does not share a file with training.

No source files, datasets, or adapter weights are included in the GitHub repository.

## Evaluation

Twenty held-out prompts were generated greedily (temperature 0, max 64 tokens):

| Metric | Base | RiverGPT-Coder pilot |
|---|---:|---:|
| Mean SequenceMatcher ratio | 0.145 | **0.532** |
| Exact line match | 0/20 | 0/20 |
| `;;` in output | 0 | 0 |

Selected outputs:

- Exact: `int m = *max_element(all(w));`
- Exact: `sorting::insertionSort(arr2, 5);`
- Near miss: expected `assert(test_1 == 4);`, generated `assert(test_1 == 4;`
- Failure: repeated `col = colvector(col);` several times

## Intended use

- Local, offline C++ completion in RideCPP.
- Single-file algorithm and coursework code.
- Experiments with FIM prompts and LoRA adapters on Apple Silicon.

## Limitations

- Small pilot: 100 training steps and 1,200 examples; expect overfitting.
- C++ only.
- Semantic correctness is not guaranteed; the model can choose the wrong variable or repeat a statement.
- Not project-aware: no cross-file retrieval or type checking at generation time.
- No clangd validation yet.
- The model is not a substitute for compiling or reviewing the code.

## Environmental impact

Trained locally on an Apple M5 Pro with 24 GB unified memory. The pilot used under 2.4 GB peak MLX memory and ran for minutes rather than hours. The exact energy use was not measured.

## License

The base model is Apache-2.0. The adapter is intended to be released under Apache-2.0. Training data licenses are listed in the GitHub repository's `DATA_LICENSES.md`.
