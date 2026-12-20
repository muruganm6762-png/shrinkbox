import json
from pathlib import Path

p = Path(__file__).parent / "runs" / "bench.jsonl"
if not p.exists():
    print("No runs/bench.jsonl found yet.")
    raise SystemExit(1)

rows = [
    json.loads(line)
    for line in p.read_text(encoding="utf-8").splitlines()
    if line.strip()
]

print(f"{'name':<24} {'ctx':>5} {'n_pred':>6} {'ram':>6} {'sec':>6} {'tps':>7} {'tps/GB':>7}")
print("-" * 67)
for r in rows:
    print(
        f"{r['name']:<24} {r['ctx_size']:>5} {r['n_predict']:>6} "
        f"{r['free_ram_mb']:>6} {r['elapsed_sec']:>6.2f} "
        f"{str(r['eval_tps']):>7} {str(r['tps_per_free_gb']):>7}"
    )