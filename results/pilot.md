# Pilot results

## Runs

All runs use `mlx-community/Qwen2.5-Coder-1.5B-4bit`, LoRA rank 8 on 8 layers, batch 1, gradient checkpointing, mask-prompt, seed 42.

| Run | Iters | Terminator | Val loss | Peak MLX | Peak CPU | Notes |
|---|---:|---|---:|---:|---:|---|
| pilot | 20 | `<|endoftext|>` | 3.507 → 1.100 | 2.34 GB | not measured | first smoke test |
| pilot100 | 100 | `<|endoftext|>` | 3.538 → 0.697 | 2.40 GB | 64.6% | wrong FIM terminator |
| pilotpad | 100 | `<|fim_pad|>` | 3.764 → 0.771 | 2.38 GB | 60.5% | current adapter |

Resource caps on the training machine: disk <25 GB, memory <4 GB, CPU <200%. The pilot stayed at 1.4 GB disk, 1.15 GB process RSS, 2.38 GB MLX peak, 60.5% CPU.

## Generation comparison

20 held-out prompts, greedy decoding, max 64 tokens, padding tokens stripped:

| Metric | Base | pilotpad |
|---|---:|---:|
| Mean SequenceMatcher ratio | 0.145 | **0.532** |
| Exact | 0 | 0 |
| `;;` | 0 | 0 |
| Peak generation memory | 1.64 GB | 2.00 GB |

## Qualitative examples

| Expected | Base | Tuned |
|---|---|---|
| `int m = *max_element(all(w));` | empty | exact |
| `sorting::insertionSort(arr2, 5);` | line plus extra asserts | exact |
| `assert(test_1 == 4);` | empty | `assert(test_1 == 4;` |
| `vi col(m); iota(all(col), 0);` | empty | `col = colvector(col);` repeated |

The tuned model learned the FIM shape and common line patterns, but it still gets arguments wrong, drops closing punctuation, and can repeat tokens. Exact whole-line match is a hard metric; 0/20 is expected for a pilot of this size.

## Next steps

1. Add the four extra permissive repositories and generate 5k–10k examples.
2. Train 500–1,000 steps and keep a held-out split by repository and file.
3. Add syntax checks: compile the combined prefix/middle/suffix with `clang++ -fsyntax-only`, and validate referenced symbols with clangd.
4. Convert the LoRA adapter to GGUF and test it through Ollama in `RideCpp-Test`.
5. Publish the adapter to Hugging Face once an account is available.
