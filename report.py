import json
from pathlib import Path

root = Path(__file__).parent
src = root / "runs" / "bench.jsonl"
if not src.exists():
    print("No runs/bench.jsonl found yet.")
    raise SystemExit(1)

rows = [
    json.loads(line)
    for line in src.read_text(encoding="utf-8").splitlines()
    if line.strip()
]

header = "| Name | ctx | n_pred | Free RAM (MB) | Sec | eval_tps | tps/GB |\n| :--- | ---: | ---: | ---: | ---: | ---: | ---: |"
body = "\n".join(
    f"| `{r['name']}` | {r['ctx_size']} | {r['n_predict']} | "
    f"{r['free_ram_mb']} | {r['elapsed_sec']:.2f} | "
    f"{r['eval_tps']} | {r['tps_per_free_gb']} |"
    for r in rows
)
print(f"{header}\n{body}")