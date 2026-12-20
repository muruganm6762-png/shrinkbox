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
Run `python report.py` and paste the output here.
