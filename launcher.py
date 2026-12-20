import csv
import json
import re
import platform
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RUNS_DIR = ROOT / "runs"
RUNS_DIR.mkdir(exist_ok=True)

FIELDNAMES = [
    "name",
    "status",
    "disk_mb",
    "ngl",
    "ctx_size",
    "n_predict",
    "free_ram_mb",
    "elapsed_sec",
    "returncode",
]


def get_free_ram_mb() -> int:
    if platform.system() == "Windows":
        import ctypes

        class MEMORYSTATUSEX(ctypes.Structure):
            _fields_ = [
                ("dwLength", ctypes.c_ulong),
                ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong),
                ("sullAvailExtendedVirtual", ctypes.c_ulonglong),
            ]

        stat = MEMORYSTATUSEX()
        stat.dwLength = ctypes.sizeof(stat)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat))
        return int(stat.ullAvailPhys // (1024 * 1024))

    meminfo = {}
    with open("/proc/meminfo", "r", encoding="utf-8") as f:
        for line in f:
            parts = line.split(":")
            if len(parts) == 2:
                meminfo[parts[0].strip()] = int(parts[1].strip().split()[0])
    avail_kb = meminfo.get("MemAvailable", meminfo.get("MemFree", 0))
    return avail_kb // 1024


def get_free_disk_mb(path: Path) -> int:
    usage = shutil.disk_usage(path)
    return int(usage.free // (1024 * 1024))


def check_fit(manifest: dict, free_ram: int | None = None) -> tuple[bool, str, int]:
    if free_ram is None:
        free_ram = get_free_ram_mb()
    free_disk = get_free_disk_mb(ROOT)
    need_ram = int(manifest.get("min_free_ram_mb", 2500))
    need_disk = int(manifest.get("disk_mb", 500)) + 512

    if free_ram < need_ram:
        return False, f"BLOCKED: Need {need_ram} MB free RAM, only {free_ram} MB available.", free_ram
    if free_disk < need_disk:
        return False, f"BLOCKED: Need {need_disk} MB free disk, only {free_disk} MB available.", free_ram
    return True, f"FIT OK: free_ram={free_ram} MB, free_disk={free_disk} MB", free_ram


def parse_eval_tps(stderr_text: str) -> float | None:
    for pat in (r"eval time\s*=.*?,\s*([0-9.]+)\s*tokens per second", r"decoded\s+\d+\s+tokens\s+in\s+[0-9.]+\s*s,\s*([0-9.]+)\s*t/s"):
        m=re.search(pat, stderr_text, re.IGNORECASE)
        if m: return float(m.group(1))
    return None

def run_gguf(manifest: dict, prompt: str, llama_bin: str, free_ram_mb: int) -> dict:
    artifact = (ROOT / manifest["artifact"]).resolve()
    disk_mb = round(artifact.stat().st_size / (1024 * 1024), 1) if artifact.exists() else -1
    ngl = int(manifest.get("recommended_gpu_layers", 0))
    ctx = int(manifest.get("ctx_size", 1024))
    n_predict = int(manifest.get("n_predict", 64))
    timeout_sec = int(manifest.get("timeout_sec", 120))

    cmd = [
        llama_bin,
        "-m", str(artifact),
        "-c", str(ctx),
        "-ngl", str(ngl),
        "-no-cnv",
        "-p", prompt,
        "-n", str(n_predict),
    ]

    t0 = time.perf_counter()
    stdout_tail = ""
    stderr_tail = ""
    try:
        proc = subprocess.run(
            cmd,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_sec,
        )
        rc = proc.returncode
        stdout_tail = proc.stdout[-1200:].strip()
        full_stderr = proc.stderr
        stderr_tail = full_stderr[-400:].strip()
    except subprocess.TimeoutExpired as exc:
        rc = -1
        raw_out = exc.stdout.decode("utf-8", errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        raw_err = exc.stderr.decode("utf-8", errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
        stdout_tail = raw_out[-1200:].strip()
        stderr_tail = f"TIMEOUT after {timeout_sec}s: {raw_err[-300:]}"

    elapsed = round(time.perf_counter() - t0, 2)
    status = "OK" if rc == 0 else ("TIMEOUT" if rc == -1 else "ERR")

    (RUNS_DIR / "last_output.txt").write_text(
        f"status={status} exit={rc} elapsed={elapsed}s ctx={ctx} n_predict={n_predict} free_ram={free_ram_mb}MB\n"
        f"--- STDOUT ---\n{stdout_tail}\n"
        f"--- STDERR ---\n{stderr_tail}\n",
        encoding="utf-8",
    )

    tps = parse_eval_tps(full_stderr if "full_stderr" in locals() else stderr_tail)
    bench_row = {"name": manifest["name"], "status": status, "disk_mb": disk_mb, "ngl": ngl, "ctx_size": ctx, "n_predict": n_predict, "free_ram_mb": free_ram_mb, "elapsed_sec": elapsed, "eval_tps": tps, "tps_per_free_gb": round(tps / (free_ram_mb / 1024), 2) if (tps and free_ram_mb > 0) else None, "returncode": rc}
    with open(RUNS_DIR / "bench.jsonl", "a", encoding="utf-8") as bf:
        bf.write(json.dumps(bench_row) + "\n")

    return {
        "name": manifest["name"],
        "status": status,
        "disk_mb": disk_mb,
        "ngl": ngl,
        "ctx_size": ctx,
        "n_predict": n_predict,
        "free_ram_mb": free_ram_mb,
        "elapsed_sec": elapsed,
        "returncode": rc,
        "stderr_tail": stderr_tail,
    }


def log_run(row: dict) -> None:
    log_path = RUNS_DIR / "metrics.csv"
    write_header = not log_path.exists()
    with open(log_path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        if write_header:
            writer.writeheader()
        writer.writerow({k: row.get(k, "") for k in FIELDNAMES})


def main() -> None:
    if len(sys.argv) < 3:
        print("Usage: python launcher.py <manifest.json> <llama-bin-path> [prompt]")
        sys.exit(1)

    manifest = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    llama_bin = sys.argv[2]
    prompt = sys.argv[3] if len(sys.argv) > 3 else "Summarize this in two lines."

    ok, msg, free_ram_mb = check_fit(manifest)
    print(msg)
    if not ok:
        artifact = (ROOT / manifest["artifact"]).resolve()
        disk_mb = round(artifact.stat().st_size / (1024 * 1024), 1) if artifact.exists() else -1
        log_run({
            "name": manifest["name"],
            "status": "BLOCKED",
            "disk_mb": disk_mb,
            "ngl": int(manifest.get("recommended_gpu_layers", 0)),
            "ctx_size": int(manifest.get("ctx_size", 1024)),
            "n_predict": int(manifest.get("n_predict", 64)),
            "free_ram_mb": free_ram_mb,
            "elapsed_sec": 0,
            "returncode": 2,
        })
        sys.exit(2)

    result = run_gguf(manifest, prompt, llama_bin, free_ram_mb)
    log_run(result)
    print(
        f"Done in {result['elapsed_sec']}s | exit={result['returncode']} | "
        f"ctx={result['ctx_size']} | free_ram={result['free_ram_mb']} MB | size={result['disk_mb']} MB"
    )
    if result["returncode"] != 0:
        print(result["stderr_tail"])


if __name__ == "__main__":
    main()