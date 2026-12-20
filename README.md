# ShrinkBox

Lightweight CLI benchmarking suite for running and comparing small-model GGUF configurations on memory-constrained systems (8 GB RAM, 400 MB VRAM budget).

## Features
- **Admission gate (`launcher.py`):** Blocks runs when free RAM drops below `min_free_ram_mb` (default `1600` MB for alt/fast profiles).
- **Multi-manifest routing:** Swap models and context/prediction profiles via JSON manifests.
- **Telemetry:** Appends structured run metrics (`eval_tps`, `tps_per_free_gb`, `free_ram_mb`, `elapsed_sec`) to `runs/bench.jsonl` and saves raw completions to `runs/last_output.txt`.
- **Leaderboard (`summary.py` & `report.py`):** Terminal table and Markdown export.

## Quickstart
```bat
shrink-alt.cmd
shrink-qwen25.cmd "Explain RAM in one line."
python summary.py
python report.py
```

## Benchmark Results

| Name | ctx | n_pred | Free RAM (MB) | Sec | eval_tps | tps/GB |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `qwen3.5-0.8b-iq4` | 1024 | 64 | 2692 | 5.61 | 28.51 | 10.84 |
| `qwen3.5-0.8b-iq4-fast` | 512 | 96 | 2655 | 3.80 | 33.46 | 12.91 |
| `qwen3.5-0.8b-iq4-fast` | 512 | 96 | 2255 | 3.82 | 43.48 | 19.74 |
| `qwen2.5-0.5b-q4km` | 512 | 96 | 2163 | 2.25 | 86.91 | 41.14 |
| `qwen2.5-0.5b-q4km` | 512 | 96 | 2036 | 2.93 | 84.47 | 42.48 |
| `smollm2-360m-q4km` | 512 | 96 | 2197 | 6.00 | 8.55 | 3.99 |
