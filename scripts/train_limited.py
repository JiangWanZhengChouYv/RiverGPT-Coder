#!/usr/bin/env python3
"""Run mlx_lm.lora with a hard memory ceiling and report peak usage."""
import os
import runpy
import sys

import mlx.core as mx

LIMIT_GB = float(os.environ.get("MLX_MEMORY_LIMIT_GB", "3.0"))
mx.set_memory_limit(int(LIMIT_GB * 1024**3))
mx.set_cache_limit(256 * 1024**2)
print(f"[limits] memory_limit={LIMIT_GB:.1f}GB cache_limit=0.25GB", file=sys.stderr, flush=True)
mx.reset_peak_memory()

try:
    runpy.run_module("mlx_lm.lora", run_name="__main__")
finally:
    peak = mx.get_peak_memory() / 1024**3
    active = mx.get_active_memory() / 1024**3
    print(f"[limits] peak={peak:.2f}GB active={active:.2f}GB", file=sys.stderr, flush=True)
