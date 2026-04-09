# Vexel vs Python Benchmark Suite — Build Spec

## What to build

A benchmark suite that runs the same algorithms in both Vexel and Python,
then displays the results side-by-side in a colored terminal table.

Run everything with one command:
```
python run_benchmarks.py
```

---

## File structure to create

```
benchmarks/
├── BENCHMARK_SPEC.md         ← this file
├── run_benchmarks.py         ← Python orchestrator (run this)
├── vx/
│   ├── fib.vx
│   ├── primes.vx
│   ├── sort.vx
│   ├── strings.vx
│   └── matrix.vx
└── py/
    ├── fib.py
    ├── primes.py
    ├── sort.py
    ├── strings.py
    └── matrix.py
```

---

## Timing helper (use in every .vx file)

Every Vexel file needs this function to get millisecond precision on Windows:

```vexel
fn get_ms() -> int:
    let out: str = shell("powershell -NoProfile -Command \"[int64](([datetime]::UtcNow - [datetime]'1970-01-01').TotalMilliseconds)\"")
    return to_int(str_trim(out))
```

Every benchmark (both .vx and .py) must print exactly this to stdout when done:
```
TIME_MS:1234
```
Nothing else. The orchestrator parses this line.

---

## Benchmarks to implement

### 1. Fibonacci — recursive fib(38), run 5 times

**vx/fib.vx**
```vexel
fn get_ms() -> int:
    let out: str = shell("powershell -NoProfile -Command \"[int64](([datetime]::UtcNow - [datetime]'1970-01-01').TotalMilliseconds)\"")
    return to_int(str_trim(out))

fn fib(n: int) -> int:
    if n <= 1:
        return n
    return fib(n - 1) + fib(n - 2)

fn main():
    let start: int = get_ms()
    for i in 0..5:
        fib(38)
    let elapsed: int = get_ms() - start
    print("TIME_MS:" + str(elapsed))
```

**py/fib.py**
```python
import time

def fib(n):
    if n <= 1: return n
    return fib(n-1) + fib(n-2)

start = time.perf_counter()
for _ in range(5):
    fib(38)
ms = int((time.perf_counter() - start) * 1000)
print(f"TIME_MS:{ms}")
```

---

### 2. Prime Sieve — sieve of Eratosthenes up to 1,000,000, run 10 times

**vx/primes.vx**
```vexel
fn get_ms() -> int:
    let out: str = shell("powershell -NoProfile -Command \"[int64](([datetime]::UtcNow - [datetime]'1970-01-01').TotalMilliseconds)\"")
    return to_int(str_trim(out))

fn count_primes(limit: int) -> int:
    let sieve: bool[] = [true for i in 0..limit]
    let i: int = 2
    while i * i < limit:
        if sieve[i]:
            let j: int = i * i
            while j < limit:
                sieve[j] = false
                j = j + i
        i = i + 1
    let count: int = 0
    for v in sieve:
        if v:
            count += 1
    return count

fn main():
    let start: int = get_ms()
    for i in 0..10:
        count_primes(1000000)
    let elapsed: int = get_ms() - start
    print("TIME_MS:" + str(elapsed))
```

**py/primes.py**
```python
import time

def count_primes(limit):
    sieve = [True] * limit
    i = 2
    while i * i < limit:
        if sieve[i]:
            j = i * i
            while j < limit:
                sieve[j] = False
                j += i
        i += 1
    return sum(sieve)

start = time.perf_counter()
for _ in range(10):
    count_primes(1_000_000)
ms = int((time.perf_counter() - start) * 1000)
print(f"TIME_MS:{ms}")
```

---

### 3. Bubble Sort — sort 5000 random integers, run 5 times

**vx/sort.vx**
```vexel
fn get_ms() -> int:
    let out: str = shell("powershell -NoProfile -Command \"[int64](([datetime]::UtcNow - [datetime]'1970-01-01').TotalMilliseconds)\"")
    return to_int(str_trim(out))

fn bubble_sort(arr: int[]):
    let n: int = arr.len()
    for i in 0..n:
        for j in 0..(n - i - 1):
            if arr[j] > arr[j + 1]:
                let tmp: int = arr[j]
                arr[j] = arr[j + 1]
                arr[j + 1] = tmp

fn main():
    let start: int = get_ms()
    for i in 0..5:
        let data: int[] = [rand_int(0, 10000) for x in 0..5000]
        bubble_sort(data)
    let elapsed: int = get_ms() - start
    print("TIME_MS:" + str(elapsed))
```

**py/sort.py**
```python
import time, random

def bubble_sort(arr):
    n = len(arr)
    for i in range(n):
        for j in range(n - i - 1):
            if arr[j] > arr[j+1]:
                arr[j], arr[j+1] = arr[j+1], arr[j]

start = time.perf_counter()
for _ in range(5):
    data = [random.randint(0, 10000) for _ in range(5000)]
    bubble_sort(data)
ms = int((time.perf_counter() - start) * 1000)
print(f"TIME_MS:{ms}")
```

---

### 4. String Operations — build a string by concatenating 50,000 times

**vx/strings.vx**
```vexel
fn get_ms() -> int:
    let out: str = shell("powershell -NoProfile -Command \"[int64](([datetime]::UtcNow - [datetime]'1970-01-01').TotalMilliseconds)\"")
    return to_int(str_trim(out))

fn main():
    let start: int = get_ms()
    for run in 0..3:
        let result: str = ""
        for i in 0..50000:
            result = result + "x"
        let l: int = str_find(result, "x")
    let elapsed: int = get_ms() - start
    print("TIME_MS:" + str(elapsed))
```

**py/strings.py**
```python
import time

start = time.perf_counter()
for _ in range(3):
    result = ""
    for i in range(50_000):
        result += "x"
    _ = result.find("x")
ms = int((time.perf_counter() - start) * 1000)
print(f"TIME_MS:{ms}")
```

---

### 5. Matrix Multiply — multiply two 100x100 matrices, run 5 times

**vx/matrix.vx**
```vexel
fn get_ms() -> int:
    let out: str = shell("powershell -NoProfile -Command \"[int64](([datetime]::UtcNow - [datetime]'1970-01-01').TotalMilliseconds)\"")
    return to_int(str_trim(out))

fn make_matrix(size: int) -> float[]:
    return [float(rand_int(0, 10)) for i in 0..(size * size)]

fn mat_mul(a: float[], b: float[], size: int) -> float[]:
    let c: float[] = [0.0 for i in 0..(size * size)]
    for i in 0..size:
        for j in 0..size:
            let sum: float = 0.0
            for k in 0..size:
                sum = sum + a[i * size + k] * b[k * size + j]
            c[i * size + j] = sum
    return c

fn main():
    let size: int = 100
    let start: int = get_ms()
    for run in 0..5:
        let a: float[] = make_matrix(size)
        let b: float[] = make_matrix(size)
        mat_mul(a, b, size)
    let elapsed: int = get_ms() - start
    print("TIME_MS:" + str(elapsed))
```

**py/matrix.py**
```python
import time, random

def make_matrix(size):
    return [float(random.randint(0, 10)) for _ in range(size * size)]

def mat_mul(a, b, size):
    c = [0.0] * (size * size)
    for i in range(size):
        for j in range(size):
            s = 0.0
            for k in range(size):
                s += a[i * size + k] * b[k * size + j]
            c[i * size + j] = s
    return c

start = time.perf_counter()
for _ in range(5):
    a = make_matrix(100)
    b = make_matrix(100)
    mat_mul(a, b, 100)
ms = int((time.perf_counter() - start) * 1000)
print(f"TIME_MS:{ms}")
```

---

## Orchestrator — run_benchmarks.py

This is the main file that runs everything and prints the side-by-side table.

```python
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
```

---

## How to run

```bash
cd benchmarks
python run_benchmarks.py
```

Make sure `vexel` is on your PATH (or change `VEXEL_CMD` at the top of `run_benchmarks.py`
to `"python ../main.py"` if you're running from source).

---

## What the output looks like

```
  ▄█ VEXEL  vs  PYTHON  — Benchmark Suite
  Native LLVM compilation vs CPython interpreter

  BENCHMARK                VEXEL                      PYTHON                      SPEEDUP
  ─────────────────────────────────────────────────────────────────────────────────────────

  Fibonacci(38)           312 ms  ████░░░░░░░░░░░░░░░░  18400 ms  ████████████████████   58.9x
  recursive · 5 runs

  Prime Sieve(1M)         890 ms  ██░░░░░░░░░░░░░░░░░░   9200 ms  ████████████████████   10.3x
  Eratosthenes · 10 runs

  Bubble Sort(5k)         140 ms  █░░░░░░░░░░░░░░░░░░░   4100 ms  ████████████████████   29.2x
  random ints · 5 runs

  String Concat           210 ms  ███░░░░░░░░░░░░░░░░░   1800 ms  ████████████████████    8.5x
  50k appends · 3 runs

  Matrix Mul(100x100)     380 ms  ███░░░░░░░░░░░░░░░░░   7600 ms  ████████████████████   20.0x
  float ops · 5 runs

  ────────────────────────────────────────────────────────────────────────
  Summary
  Average speedup : 25.4x faster
  Best result     : 58.9x  (Fibonacci(38))
  Total time Vexel: 1932 ms
  Total time Python: 41100 ms

  Vexel compiles to native x64 via LLVM.  Python runs on CPython interpreter.
```

---

## Notes for Claude implementing this

- All `.vx` files go in `benchmarks/vx/`, all `.py` files in `benchmarks/py/`
- Every benchmark file must print `TIME_MS:N` on its own line and nothing else (except during the operation itself — the orchestrator only looks for the TIME_MS line)
- The `get_ms()` function in Vexel uses PowerShell — this is Windows only. If on Linux/macOS, replace with `shell("date +%s%3N")` which gives milliseconds on bash
- `VEXEL_CMD` in `run_benchmarks.py` defaults to `"vexel"` — change it to the correct path if needed
- The orchestrator runs benchmarks **sequentially** (not in parallel) to avoid interference between timing measurements
- Do not use `numpy` or any Python libraries in the Python benchmarks — pure Python only, otherwise the comparison is unfair
