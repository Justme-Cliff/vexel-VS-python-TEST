import subprocess
import sys
import os

# ── ANSI colors ──────────────────────────────────────────────
RESET  = "\033[0m"
BOLD   = "\033[1m"
DIM    = "\033[2m"
YELLOW = "\033[93m"
CYAN   = "\033[96m"
GREEN  = "\033[92m"
RED    = "\033[91m"
WHITE  = "\033[97m"
BG_DARK = "\033[48;5;235m"

# ── Config ────────────────────────────────────────────────────
VEXEL_CMD = "vexel"   # change to "python main.py" if vexel not on PATH
BASE_DIR  = os.path.dirname(os.path.abspath(__file__))

BENCHMARKS = [
    {
        "name":   "Fibonacci(38)",
        "detail": "recursive · 5 runs",
        "vx":     "vx/fib.vx",
        "py":     "py/fib.py",
    },
    {
        "name":   "Prime Sieve(1M)",
        "detail": "Eratosthenes · 10 runs",
        "vx":     "vx/primes.vx",
        "py":     "py/primes.py",
    },
    {
        "name":   "Bubble Sort(5k)",
        "detail": "random ints · 5 runs",
        "vx":     "vx/sort.vx",
        "py":     "py/sort.py",
    },
    {
        "name":   "String Concat",
        "detail": "50k appends · 3 runs",
        "vx":     "vx/strings.vx",
        "py":     "py/strings.py",
    },
    {
        "name":   "Matrix Mul(100x100)",
        "detail": "float ops · 5 runs",
        "vx":     "vx/matrix.vx",
        "py":     "py/matrix.py",
    },
]

# ── Helpers ───────────────────────────────────────────────────
def parse_ms(output: str) -> int:
    for line in output.splitlines():
        if "TIME_MS:" in line:
            try:
                return int(line.split("TIME_MS:")[1].strip())
            except:
                pass
    return -1

def run(cmd: str, cwd: str) -> tuple[int, str]:
    try:
        result = subprocess.run(
            cmd, shell=True, capture_output=True, text=True, cwd=cwd, timeout=120
        )
        return parse_ms(result.stdout), result.stdout + result.stderr
    except subprocess.TimeoutExpired:
        return -1, "TIMEOUT"
    except Exception as e:
        return -1, str(e)

def bar(ms: int, max_ms: int, width: int = 20) -> str:
    if max_ms == 0 or ms < 0:
        return "─" * width
    filled = int((ms / max_ms) * width)
    return "█" * filled + "░" * (width - filled)

def speedup_color(x: float) -> str:
    if x >= 20:  return GREEN
    if x >= 5:   return YELLOW
    return CYAN

# ── Header ────────────────────────────────────────────────────
def print_header():
    os.system("cls" if os.name == "nt" else "clear")
    print()
    print(f"  {BOLD}{YELLOW}▄█ VEXEL{RESET}  {DIM}vs{RESET}  {BOLD}{CYAN}PYTHON{RESET}  {DIM}— Benchmark Suite{RESET}")
    print(f"  {DIM}Native LLVM compilation vs CPython interpreter{RESET}")
    print()

# ── Table ─────────────────────────────────────────────────────
def print_table(results: list):
    col_name    = 22
    col_time    = 10
    col_bar     = 22
    col_speedup = 10

    # Header row
    header = (
        f"  {'BENCHMARK':<{col_name}}"
        f"  {YELLOW}{'VEXEL':>{col_time}}{RESET}"
        f"  {'':>{col_bar}}"
        f"  {CYAN}{'PYTHON':>{col_time}}{RESET}"
        f"  {'':>{col_bar}}"
        f"  {'SPEEDUP':>{col_speedup}}"
    )
    divider = f"  {'─' * (col_name + col_time + col_bar + col_time + col_bar + col_speedup + 10)}"

    print(f"{BOLD}{header}{RESET}")
    print(f"{DIM}{divider}{RESET}")

    for r in results:
        name    = r["name"]
        detail  = r["detail"]
        vx_ms   = r["vx_ms"]
        py_ms   = r["py_ms"]
        speedup = r["speedup"]

        max_ms  = max(vx_ms if vx_ms > 0 else 0, py_ms if py_ms > 0 else 0)

        vx_str  = f"{vx_ms} ms" if vx_ms >= 0 else "ERROR"
        py_str  = f"{py_ms} ms" if py_ms >= 0 else "ERROR"
        vx_bar  = bar(vx_ms, max_ms)
        py_bar  = bar(py_ms, max_ms)

        if speedup > 0:
            sc = speedup_color(speedup)
            sp_str = f"{sc}{BOLD}{speedup:.1f}x{RESET}"
        else:
            sp_str = f"{DIM}N/A{RESET}"

        name_col = f"{BOLD}{WHITE}{name}{RESET}\n  {' ' * 0}{DIM}{detail}{RESET}"

        print(
            f"  {BOLD}{WHITE}{name:<{col_name}}{RESET}"
            f"  {YELLOW}{vx_str:>{col_time}}{RESET}"
            f"  {YELLOW}{vx_bar:<{col_bar}}{RESET}"
            f"  {CYAN}{py_str:>{col_time}}{RESET}"
            f"  {CYAN}{py_bar:<{col_bar}}{RESET}"
            f"  {sp_str}"
        )
        print(f"  {DIM}{'':>{col_name}}  {detail}{RESET}")
        print()

# ── Summary ───────────────────────────────────────────────────
def print_summary(results: list):
    valid = [r for r in results if r["speedup"] > 0]
    if not valid:
        return
    avg   = sum(r["speedup"] for r in valid) / len(valid)
    best  = max(valid, key=lambda r: r["speedup"])
    total_vx = sum(r["vx_ms"] for r in valid if r["vx_ms"] > 0)
    total_py = sum(r["py_ms"] for r in valid if r["py_ms"] > 0)

    print(f"  {DIM}{'─' * 80}{RESET}")
    print(f"  {BOLD}Summary{RESET}")
    print(f"  Average speedup : {GREEN}{BOLD}{avg:.1f}x faster{RESET}")
    print(f"  Best result     : {GREEN}{BOLD}{best['speedup']:.1f}x{RESET}  ({best['name']})")
    print(f"  Total time Vexel: {YELLOW}{total_vx} ms{RESET}")
    print(f"  Total time Python: {CYAN}{total_py} ms{RESET}")
    print()
    print(f"  {DIM}Vexel compiles to native x64 via LLVM.  Python runs on CPython interpreter.{RESET}")
    print()

# ── Main ──────────────────────────────────────────────────────
def main():
    print_header()
    print(f"  {DIM}Running {len(BENCHMARKS)} benchmarks — this may take a minute...{RESET}\n")

    results = []

    for i, bench in enumerate(BENCHMARKS):
        name   = bench["name"]
        detail = bench["detail"]
        vx_path = os.path.join(BASE_DIR, bench["vx"])
        py_path = os.path.join(BASE_DIR, bench["py"])

        # Show progress
        print(f"  {DIM}[{i+1}/{len(BENCHMARKS)}] Running {name}...{RESET}", end="", flush=True)

        vx_ms, _ = run(f"{VEXEL_CMD} run {vx_path}", BASE_DIR)
        py_ms, _ = run(f"python {py_path}", BASE_DIR)

        speedup = round(py_ms / vx_ms, 1) if vx_ms > 0 and py_ms > 0 else -1

        results.append({
            "name":    name,
            "detail":  detail,
            "vx_ms":   vx_ms,
            "py_ms":   py_ms,
            "speedup": speedup,
        })

        print(f"  {GREEN}done{RESET}")

    # Clear and reprint everything clean
    print_header()
    print_table(results)
    print_summary(results)

if __name__ == "__main__":
    main()
