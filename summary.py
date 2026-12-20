import argparse
import json
from pathlib import Path

parser = argparse.ArgumentParser(
    description="Display ShrinkBox benchmark leaderboard."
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

rows.sort(key=lambda r: r.get("eval_tps", 0), reverse=True)

print(f"Source: {src.relative_to(root)}")
print(
    f"{'Name':<22} {'ctx':>4} {'n_pred':>6} {'FreeMB':>7} "
    f"{'Sec':>7} {'eval_tps':>9} {'tps/GB':>7}"
)
print("-" * 70)
for r in rows:
    print(
        f"{r['name']:<22} {r['ctx_size']:>4} {r['n_predict']:>6} "
        f"{r['free_ram_mb']:>7} {r['elapsed_sec']:>7.2f} "
        f"{r['eval_tps']:>9} {r['tps_per_free_gb']:>7}"
    )