import argparse
import json
from pathlib import Path

parser = argparse.ArgumentParser(
    description="Export ShrinkBox benchmark results as Markdown."
)
parser.add_argument("--model", help="Filter rows by exact model manifest name")
parser.add_argument(
    "--example",
    action="store_true",
    help="Use runs/bench.example.jsonl instead of runs/bench.jsonl",
)
args = parser.parse_args()

root = Path(__file__).parent
src = root / "runs" / ("bench.example.jsonl" if args.example else "bench.jsonl")
if not src.exists():
    fallback = root / "runs" / "bench.example.jsonl"
    if fallback.exists():
        src = fallback
    else:
        print("No benchmark JSONL file found.")
        raise SystemExit(1)

rows = [
    json.loads(line)
    for line in src.read_text(encoding="utf-8").splitlines()
    if line.strip()
]
if args.model:
    rows = [r for r in rows if r.get("name") == args.model]
if not rows:
    print(f"No matching rows in {src.name}.")
    raise SystemExit(1)

header = (
    "| Name | ctx | n_pred | Free RAM (MB) | Sec | eval_tps | tps/GB |\n"
    "| :--- | ---: | ---: | ---: | ---: | ---: | ---: |"
)
body = "\n".join(
    f"| `{r['name']}` | {r['ctx_size']} | {r['n_predict']} | "
    f"{r['free_ram_mb']} | {r['elapsed_sec']:.2f} | "
    f"{r['eval_tps']} | {r['tps_per_free_gb']} |"
    for r in rows
)
print(f"{header}\n{body}")