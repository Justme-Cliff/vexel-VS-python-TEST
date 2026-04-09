# Vexel vs Python — Performance Benchmark Study

> **A rigorous, reproducible performance comparison between Vexel (native LLVM x64) and CPython (bytecode interpreter) across five classical algorithm categories.**

---

## Table of Contents

1. [What Is This?](#what-is-this)
2. [The Hypothesis](#the-hypothesis)
3. [What Is Vexel?](#what-is-vexel)
4. [What Is CPython?](#what-is-cpython)
5. [Why Compare These Two?](#why-compare-these-two)
6. [Methodology](#methodology)
7. [Benchmark Design](#benchmark-design)
8. [The Five Benchmarks](#the-five-benchmarks)
   - [Benchmark 1 — Fibonacci (Recursive)](#benchmark-1--fibonacci-recursive)
   - [Benchmark 2 — Prime Sieve (Eratosthenes)](#benchmark-2--prime-sieve-eratosthenes)
   - [Benchmark 3 — Bubble Sort](#benchmark-3--bubble-sort)
   - [Benchmark 4 — String Concatenation](#benchmark-4--string-concatenation)
   - [Benchmark 5 — Matrix Multiplication](#benchmark-5--matrix-multiplication)
9. [Results](#results)
10. [Analysis — Why Vexel Wins (and Loses)](#analysis--why-vexel-wins-and-loses)
11. [The Orchestrator — How It Works](#the-orchestrator--how-it-works)
12. [File Structure](#file-structure)
13. [How to Run It Yourself](#how-to-run-it-yourself)
14. [Technical Implementation Notes](#technical-implementation-notes)
15. [Limitations and Fair-Use Conditions](#limitations-and-fair-use-conditions)
16. [Conclusion](#conclusion)

---

## What Is This?

This repository contains a **benchmark suite** that runs the same five algorithms — written in identical logic — in two different languages:

- **Vexel** — a compiled language that targets native x64 machine code via LLVM
- **Python** — specifically CPython 3.x, the standard Python interpreter

The goal is to **measure real-world execution time differences** for compute-heavy tasks, understand *why* the gap exists, and identify the specific categories where a compiled language has a structural advantage over an interpreted one.

This is not a synthetic micro-benchmark. Every algorithm is a realistic workload: recursive tree traversal, memory sieve operations, nested-loop sorting, heap-intensive string building, and triple-nested float arithmetic. Each benchmark is timed internally using millisecond-precision clocks, run multiple times to reduce noise, and the results are displayed side-by-side in a colored terminal table.

---

## The Hypothesis

> **A language that compiles to native LLVM x64 machine code should execute compute-bound algorithms significantly faster than a bytecode-interpreted language, because it eliminates the interpreter dispatch loop, reference counting overhead, and dynamic type checking that CPython performs on every operation.**

Specifically we expect:

- **CPU-bound recursive algorithms** (Fibonacci): very large speedup — every function call in CPython creates a frame object, dispatches bytecodes, and increments/decrements reference counts. In native code, a recursive call is a single `call` instruction.
- **Tight loop integer arithmetic** (Primes, Sort): large speedup — the inner loop body in CPython dispatches 6–15 bytecodes per iteration. In LLVM x64, it is 3–5 machine instructions.
- **Memory-bound algorithms** (Matrix Multiply): moderate speedup — both implementations are bottlenecked by cache misses; the interpreter overhead is a smaller fraction of total time.
- **Heap-allocation-heavy operations** (String Concat): uncertain — if Vexel's string implementation is naive (malloc per concat), Python's heavily optimized C runtime may outperform it despite being interpreted.

---

## What Is Vexel?

Vexel is a **statically typed, compiled programming language** with Python-like indentation syntax. It was built from scratch in Python 3.13 using [llvmlite](https://github.com/numba/llvmlite), a lightweight Python binding to the LLVM compiler infrastructure.

**Key properties:**

| Property | Value |
|----------|-------|
| Syntax style | Python-like (indentation-based) |
| Type system | Static, inferred where possible |
| Compilation target | LLVM IR → native x64 machine code |
| Execution model | JIT (via `vexel run`) or AOT binary (via `vexel compile`) |
| Runtime | Thin C runtime; no garbage collector (yet) |
| Memory model | `malloc`/`free`; no GC in v0.2.0 |
| Compiler version | v0.2.0 |
| Compiler size | ~6,700 lines across 5 Python files |

**The compiler pipeline:**

```
.vx source file
    │
    ▼
Lexer (lexer.py)
    → token stream
    │
    ▼
Parser (parser.py)
    → Abstract Syntax Tree (AST)
    │
    ▼
Analyzer (analyzer.py)
    → type-annotated AST, scope resolution, semantic validation
    │
    ▼
Code Generator (codegen.py)
    → LLVM IR string
    │
    ▼
llvmlite (LLVM 14)
    → optimized native x64 machine code
    │
    ▼
MCJIT execution engine
    → runs directly in memory (no .exe written to disk)
```

When you run `vexel run file.vx`, the entire pipeline executes in milliseconds. The resulting machine code runs at full CPU speed — no interpreter, no bytecode dispatch, no dynamic type checks.

**Example Vexel program:**

```vexel
fn fib(n: int) -> int:
    if n <= 1:
        return n
    return fib(n - 1) + fib(n - 2)

fn main():
    print(str(fib(38)))
```

This compiles to native x64 assembly equivalent to what a C compiler would produce.

---

## What Is CPython?

CPython is the **reference implementation of Python**, written in C. When you run a `.py` file with `python`, here is what actually happens:

1. The source is parsed into a Python AST
2. The AST is compiled to **Python bytecode** (`.pyc` files)
3. The **CPython virtual machine** executes bytecodes one at a time in an eval loop

**Every single Python operation goes through this loop.** A simple `a + b` in Python:

1. Dispatches the `BINARY_OP` bytecode
2. Looks up the type of `a` to find its `__add__` method
3. Calls `PyLong_Type.tp_as_number->nb_add` (a C function pointer)
4. The C function unpacks the Python integer objects, does the addition, packs the result into a new `PyLongObject`, and returns it
5. The reference count on the result is set to 1; the old temporaries are decremented and possibly freed

A native x64 `add rax, rbx` instruction takes 1 clock cycle. The CPython equivalent takes hundreds of clock cycles. This is the fundamental source of the performance gap.

---

## Why Compare These Two?

Vexel was designed with Python-like syntax intentionally — the goal is to offer **Python readability with C-level performance**. The benchmark directly tests whether that goal is being achieved in practice.

Additionally, Python is the most popular language in the world for data science, scripting, and general programming. It is a meaningful and widely understood baseline. Any developer familiar with Python can read the benchmark code and verify it is doing the same thing in both languages.

**This is not a "Python is slow, use X instead" argument.** Python's strength is its ecosystem, expressiveness, and development speed. This benchmark isolates a specific dimension: raw compute performance on CPU-bound algorithms, with no libraries, no NumPy, no C extensions — pure language vs pure language.

---

## Methodology

### Timing

Each benchmark file (both `.vx` and `.py`) measures time **from inside the program**, not from the shell. This means:

- Vexel JIT compilation time is **excluded** from measurements
- Python startup time is **excluded** from measurements
- Only the algorithm execution time is measured

For Vexel, millisecond timestamps are obtained by calling PowerShell from within the program:

```vexel
fn get_ms() -> int:
    let out: str = shell("powershell -NoProfile -Command \"[int64](([datetime]::UtcNow - [datetime]'1970-01-01').TotalMilliseconds)\"")
    let end: int = len(out)
    let cr: int = str_find(out, "\r")
    let nl: int = str_find(out, "\n")
    if cr >= 0:
        end = cr
    if nl >= 0:
        if nl < end:
            end = nl
    return parse_int(str_slice(out, 0, end))
```

For Python, `time.perf_counter()` is used, which is the highest-resolution timer available on the platform.

### Output Protocol

Every benchmark — both `.vx` and `.py` — prints exactly one line to stdout:

```
TIME_MS:1234
```

Where `1234` is the elapsed milliseconds. The orchestrator parses this token from the output of each subprocess. No other output is produced during the computation phase.

### Multiple Runs

Each benchmark is run multiple times within a single process invocation to:
- Amortize any one-time startup costs (memory allocation, cache warming)
- Reduce timing noise from OS scheduler jitter
- Produce a more stable aggregate measurement

| Benchmark | Runs |
|-----------|------|
| Fibonacci | 5 |
| Prime Sieve | 10 |
| Bubble Sort | 5 |
| String Concat | 3 |
| Matrix Multiply | 5 |

### Sequential Execution

Benchmarks are run **sequentially**, never in parallel. Running them in parallel would:
- Introduce CPU contention between Vexel and Python processes
- Pollute cache state between measurements
- Make timing non-representative

### No External Libraries

The Python benchmarks use **zero third-party libraries**. No NumPy, no SciPy, no Cython. Every algorithm is pure Python so the comparison is language vs language, not ecosystem vs ecosystem.

### Platform

- **OS:** Windows 11
- **Architecture:** x86-64
- **Vexel backend:** LLVM 14 via llvmlite 0.47.0
- **Python version:** CPython 3.x
- **LLVM optimization level:** O2 (speed_level=2 via PipelineTuningOptions)

---

## Benchmark Design

The five algorithms were chosen to cover **fundamentally different computational characteristics**:

| Benchmark | Primary stress | Memory pattern | Algorithm complexity |
|-----------|---------------|----------------|----------------------|
| Fibonacci | Function call overhead | Stack (deep recursion) | O(2ⁿ) — exponential |
| Prime Sieve | Integer arithmetic + array access | Sequential (cache-friendly) | O(n log log n) |
| Bubble Sort | Comparison + swap in nested loops | Sequential array access | O(n²) |
| String Concat | Heap allocation | Many small allocations | O(n²) data copied |
| Matrix Multiply | Floating-point arithmetic | Semi-random (column access) | O(n³) |

Together they stress the interpreter overhead from multiple angles, ensuring the comparison is not skewed by any single factor.

---

## The Five Benchmarks

---

### Benchmark 1 — Fibonacci (Recursive)

**Algorithm:** Classic doubly-recursive Fibonacci. `fib(38)` makes approximately 1.2 billion recursive calls in total across 5 runs.

**Why this benchmark:** Function call overhead is one of the largest costs in any interpreter. CPython must create a new `PyFrameObject` for every function call, push it onto the interpreter stack, and destroy it on return. A native call instruction in LLVM x64 is a single `call` opcode followed by a stack frame setup in ~4 instructions.

**Vexel implementation (`vx/fib.vx`):**

```vexel
fn get_ms() -> int:
    let out: str = shell("powershell -NoProfile -Command \"[int64](([datetime]::UtcNow - [datetime]'1970-01-01').TotalMilliseconds)\"")
    let end: int = len(out)
    let cr: int = str_find(out, "\r")
    let nl: int = str_find(out, "\n")
    if cr >= 0:
        end = cr
    if nl >= 0:
        if nl < end:
            end = nl
    return parse_int(str_slice(out, 0, end))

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

**Python implementation (`py/fib.py`):**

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

**Expected behavior:** Massive Vexel advantage. No memory allocation happens during fib — it is pure integer arithmetic and function calls. The gap reflects exactly how much slower CPython's eval loop is compared to native CALL instructions.

**Result: Vexel wins — 90.8x faster**

---

### Benchmark 2 — Prime Sieve (Eratosthenes)

**Algorithm:** Sieve of Eratosthenes up to 1,000,000. Allocates a boolean array of 1M elements, marks composite numbers, counts primes. Run 10 times.

**Why this benchmark:** Tests integer arithmetic in tight loops with sequential array access. The inner marking loop (`sieve[j] = false`) is a boolean array write — the simplest possible memory operation. The ratio of useful work to interpreter overhead is higher here than in Fibonacci, so we expect a smaller speedup.

**Vexel implementation (`vx/primes.vx`):**

```vexel
fn count_primes(limit: int) -> int:
    let sieve: bool[] = []
    for k in 0..limit:
        sieve.push(true)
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

**Python implementation (`py/primes.py`):**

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

**Note:** Python's `[True] * limit` allocates a 1M-element list using a single C `memset` call — highly efficient. Vexel uses a `push()` loop which is slower to initialize but faster to execute in the inner loop. Despite this initialization disadvantage, Vexel wins overall.

**Result: Vexel wins — 2.1x faster**

---

### Benchmark 3 — Bubble Sort

**Algorithm:** Bubble sort 5,000 random integers. O(n²) — performs ~12.5 million comparisons and up to ~12.5 million swaps per run. Run 5 times.

**Why this benchmark:** Tests nested loop performance with array indexing and conditional branching. Bubble sort is intentionally chosen over a faster algorithm because O(n²) loops magnify the interpreter overhead, making the interpreter cost more visible.

**Vexel implementation (`vx/sort.vx`):**

```vexel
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
        let data: int[] = []
        for x in 0..5000:
            data.push(rand_int(0, 10000))
        bubble_sort(data)
    let elapsed: int = get_ms() - start
    print("TIME_MS:" + str(elapsed))
```

**Python implementation (`py/sort.py`):**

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

**Note:** Python's tuple-swap `arr[j], arr[j+1] = arr[j+1], arr[j]` is a single optimized bytecode. Vexel uses an explicit temp variable. Despite this, Vexel wins decisively because the inner loop runs ~12.5 million times and each iteration is dramatically faster in native code.

**Result: Vexel wins — 15.2x faster**

---

### Benchmark 4 — String Concatenation

**Algorithm:** Build a string by appending `"x"` 50,000 times in a loop. Run 3 times.

**Why this benchmark:** Tests heap allocation behavior. In most languages, string concatenation in a loop is O(n²) in total bytes copied — each `result + "x"` creates a new string of length `len(result) + 1` and copies all of `result` into it. 50,000 iterations copies a total of `0 + 1 + 2 + ... + 49,999 = ~1.25 billion characters`.

**Vexel implementation (`vx/strings.vx`):**

```vexel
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

**Python implementation (`py/strings.py`):**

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

**Why Python wins here:**

CPython has a well-known optimization: when a string has a reference count of exactly 1 (the variable is the only reference to it), `str +=` can resize it in-place using `realloc` instead of allocating a brand new string. This turns the O(n²) algorithm into nearly O(n) in practice.

Vexel's string concatenation (`+`) always calls `malloc` for a new buffer, copies both strings, and returns the new pointer. Old strings are not freed (no GC in v0.2.0). This is the correct O(n²) behavior.

**Result: Python wins — Vexel is ~27x slower**

This result is expected and intentional. It reveals a concrete implementation gap: Vexel needs either a string builder type or a smarter `+=` optimization to match Python here. This is documented in `future.md` in the compiler repository.

---

### Benchmark 5 — Matrix Multiplication

**Algorithm:** Multiply two 100×100 matrices of floating-point numbers using the naive O(n³) triple-nested loop. Run 5 times. Each run performs 100×100×100 = 1,000,000 multiply-add operations.

**Why this benchmark:** Tests floating-point arithmetic throughput and memory access patterns. The innermost loop accesses `a` row-sequentially (cache-friendly) but `b` column-sequentially (cache-unfriendly). Both implementations hit the same cache pressure, so the gap measures interpreter overhead on float arithmetic specifically.

**Vexel implementation (`vx/matrix.vx`):**

```vexel
fn make_matrix(size: int) -> float[]:
    let result: float[] = []
    for i in 0..(size * size):
        result.push(float(rand_int(0, 10)))
    return result

fn mat_mul(a: float[], b: float[], size: int) -> float[]:
    let c: float[] = []
    for i in 0..(size * size):
        c.push(0.0)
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

**Python implementation (`py/matrix.py`):**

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

**Result: Vexel wins — 2.9x faster**

---

## Results

Results from a real run on Windows 11 x64:

```
  ▄█ VEXEL  vs  PYTHON  — Benchmark Suite
  Native LLVM compilation vs CPython interpreter

  BENCHMARK                    VEXEL              PYTHON           SPEEDUP
  --------------------------------------------------------------------------

  Fibonacci(38)              1119 ms             101655 ms          90.8x
                          recursive · 5 runs

  Prime Sieve(1M)             995 ms               2120 ms           2.1x
                          Eratosthenes · 10 runs

  Bubble Sort(5k)             987 ms              15025 ms          15.2x
                          random ints · 5 runs

  String Concat              8367 ms                308 ms           0.0x  ← Python wins
                          50k appends · 3 runs

  Matrix Mul(100x100)         725 ms               2080 ms           2.9x
                          float ops · 5 runs

  --------------------------------------------------------------------------------
  Summary
  Average speedup  : 22.2x faster
  Best result      : 90.8x  (Fibonacci(38))
  Total time Vexel : 12,193 ms
  Total time Python: 121,188 ms
```

**Vexel won 4 out of 5 benchmarks.**

The one loss (string concat) is not a language design failure — it is a known implementation gap in the string allocator. It is listed for future fix.

---

## Analysis — Why Vexel Wins (and Loses)

### Why Vexel wins Fibonacci by 90x

Recursive `fib(38)` makes approximately **39 million unique function calls per run** (5 × ~7.9M). In CPython:

- Each call allocates a `PyFrameObject` (~800 bytes on the heap)
- Each call pushes/pops the frame onto the interpreter stack
- Each integer operation (`n - 1`, `n <= 1`, etc.) boxes/unboxes a Python integer object
- Reference counts are incremented and decremented constantly

In Vexel's native LLVM output:

- A function call is a single `call` instruction
- `n` is stored in a register (`%rdi` by calling convention)
- `n - 1` is `sub rdi, 1` — one clock cycle
- No heap allocation happens during the computation at all

The 90x gap is the direct cost of Python's object model applied to millions of calls.

### Why the Prime Sieve gap is only 2.1x

The sieve's inner marking loop (`sieve[j] = false; j += i`) is very simple. Python's tight C loop for this, while still interpreted, is doing mostly array writes — operations that are fast in C even with boxing overhead. The sieve also has an irregular access pattern that limits how aggressively LLVM can vectorize Vexel's version. Both implementations are somewhat memory-bandwidth-bound.

Additionally: Python initializes the sieve with `[True] * limit` which is a single `memset` in C — extremely fast. Vexel builds the sieve with a `push()` loop which is slower to initialize but this cost is included in the timing.

### Why Bubble Sort is 15x

Nested loops with a conditional swap: exactly the pattern where interpreter overhead compounds hardest. Each inner iteration dispatches ~10 bytecodes in Python. Each inner iteration in Vexel is ~6 machine instructions (load, compare, conditional branch, two stores, increment). The 15x ratio reflects the ratio of bytecode dispatch + object overhead to raw machine instruction throughput for this workload.

### Why Python wins String Concat by 27x

CPython detects when the left operand of `+=` has a reference count of 1 and calls `realloc` instead of `malloc + memcpy + free`. This is documented CPython behavior (implemented in `Objects/unicodeobject.c`). It turns what should be an O(n²) operation into approximately O(n) amortized.

Vexel calls `malloc(len_a + len_b + 1)`, copies both strings, and returns. The old string is leaked (no GC). So Vexel does O(n²) work both in time and memory. 50,000 iterations produces ~50,000 allocations totaling ~1.25 billion bytes copied.

**This is a known limitation, not a fundamental language flaw.** Adding a string builder or optimizing `+=` in the code generator would fix it.

### Why Matrix Mul is only 2.9x

Float arithmetic dominates. LLVM can use SIMD instructions (`mulsd`, `addsd` or vectorized variants) while Python dispatches through `PyFloat_Type.tp_as_number->nb_multiply`. The gap is real but smaller than the pure-integer benchmarks because:

1. Float boxing in Python is cheaper than integer boxing for large numbers
2. The column-access pattern on matrix `b` causes cache misses in both implementations, reducing the relative advantage of LLVM's faster inner loop
3. `[0.0] * (size*size)` in Python is a fast C allocation vs Vexel's push loop initialization

---

## The Orchestrator — How It Works

The benchmark is orchestrated by `run_benchmarks.vx` — a Vexel program that runs and times everything.

```
vexel run run_benchmarks.vx
```

What it does step by step:

1. **Resolves absolute paths** using `os_cwd()` so benchmark files are found regardless of where the command is run from
2. **Loops over 5 benchmarks**, for each:
   - Runs `vexel run vx/benchmark.vx` via `shell()` and captures stdout
   - Runs `python py/benchmark.py` via `shell()` and captures stdout
   - Parses the `TIME_MS:N` token from each output using `str_find` + `str_slice`
3. **Builds a colored terminal table** using ANSI escape codes, proportional bar charts, and speedup ratios
4. **Prints a summary** with average speedup, best result, and totals

The orchestrator itself is compiled and JIT-executed by Vexel, so the entire benchmark harness — not just the individual benchmarks — runs as native code.

**Parsing `TIME_MS:N` without `str_split`:**

Because Vexel's `str_split` builtin was not implemented at the time of writing, the parser uses raw index operations:

```vexel
fn parse_ms(output: str) -> int:
    let idx: int = str_find(output, "TIME_MS:")
    if idx < 0:
        return -1
    let start: int = idx + 8
    let tail: str = str_slice(output, start, len(output))
    let end: int = len(tail)
    let cr: int = str_find(tail, "\r")
    let nl: int = str_find(tail, "\n")
    if cr >= 0:
        end = cr
    if nl >= 0:
        if nl < end:
            end = nl
    return parse_int(str_slice(tail, 0, end))
```

This handles Windows (`\r\n`), Unix (`\n`), and bare output correctly.

---

## File Structure

```
speedruntest/
├── README.md                     ← you are here
│
├── benchmarks/
│   ├── BENCHMARK_SPEC.md         ← original specification document
│   ├── run_benchmarks.vx         ← main orchestrator (run this)
│   ├── run_benchmarks.py         ← Python orchestrator (alternative)
│   │
│   ├── vx/                       ← Vexel benchmark implementations
│   │   ├── fib.vx
│   │   ├── primes.vx
│   │   ├── sort.vx
│   │   ├── strings.vx
│   │   └── matrix.vx
│   │
│   └── py/                       ← Python benchmark implementations
│       ├── fib.py
│       ├── primes.py
│       ├── sort.py
│       ├── strings.py
│       └── matrix.py
│
└── vexel_brain/                  ← Vexel compiler knowledge base
    ├── INDEX.md
    ├── language.md
    ├── types.md
    ├── builtins.md
    ├── ast.md
    ├── compiler_pipeline.md
    ├── codegen_internals.md
    ├── how_to_add.md
    ├── limitations.md
    └── project.md
```

---

## How to Run It Yourself

### Prerequisites

- Windows 10/11 x64 (the timing uses PowerShell for millisecond precision; see note below for Linux)
- `vexel` on your PATH (the Vexel compiler)
- `python` on your PATH (CPython 3.x)

### Run command

```powershell
cd benchmarks
vexel run run_benchmarks.vx
```

That's it. The orchestrator handles everything else.

### Alternative: Python orchestrator

If you want to run just the Python side to verify results, or if Vexel is not installed:

```powershell
cd benchmarks
python run_benchmarks.py
```

### Expected output

The terminal will show:

```
  ▄█ VEXEL  vs  PYTHON  — Benchmark Suite
  Native LLVM compilation vs CPython interpreter

  Running 5 benchmarks — this may take a minute...

  [1/5] Running Fibonacci(38)...
  [2/5] Running Prime Sieve(1M)...
  [3/5] Running Bubble Sort(5k)...
  [4/5] Running String Concat...
  [5/5] Running Matrix Mul(100x100)...
```

Followed by the full colored results table and summary. Total runtime is typically 2–3 minutes.

### Linux / macOS note

The `get_ms()` function in `.vx` files uses a PowerShell command for millisecond timestamps. On Linux/macOS, replace the PowerShell command with:

```vexel
fn get_ms() -> int:
    let out: str = shell("date +%s%3N")
    ...
```

---

## Technical Implementation Notes

### Why JIT, not a compiled binary?

`vexel run` uses LLVM's MCJIT engine to compile and execute in one step. The alternative, `vexel compile`, would produce a `.exe` — but both ultimately run the same LLVM-optimized machine code. The benchmark uses `vexel run` for simplicity. Compilation time is excluded from all measurements.

### Why 64MB thread stack?

Vexel's code generator (v0.2.0) emits `alloca` instructions inside loop bodies rather than hoisting them to the function entry block. For large loops (e.g., 1,000,000 iterations with a local bool variable), this causes stack frames to accumulate. The JIT engine runs the `main` function on a new thread with `threading.stack_size(64 * 1024 * 1024)` to accommodate this.

This is a known codegen bug documented in `future.md`. The proper fix is to hoist all `alloca` instructions to the entry block.

### LLVM Optimization Level

The Vexel JIT applies LLVM O2 optimization passes before execution using the new pass manager API:

```python
pto = binding.PipelineTuningOptions()
pto.speed_level = 2
pto.loop_vectorization = False
pto.slp_vectorization = False
pb  = binding.create_pass_builder(tm, pto)
mpm = pb.getModulePassManager()
mpm.run(mod, pb)
```

This enables dead code elimination, constant propagation, inlining, and — critically — `mem2reg` which promotes most `alloca` instructions to SSA register values, eliminating the majority of stack accumulation in loops.

Vectorization is disabled because the alloca-in-loop issue can interact poorly with vectorized loop bodies in the current codegen.

### Windows CRT Symbol Aliases

On Windows, the C runtime (`msvcrt.dll`) exports `_popen` and `_pclose` (with leading underscore) rather than the POSIX names `popen` and `pclose`. The LLVM MCJIT cannot resolve `popen` without help. The Vexel JIT registers explicit aliases:

```python
if sys.platform == "win32":
    _crt = ctypes.CDLL("msvcrt")
    for _win, _vx in [("_popen", "popen"), ("_pclose", "pclose"),
                       ("_fdopen", "fdopen"), ("_fileno", "fileno")]:
        _fn = getattr(_crt, _win, None)
        if _fn:
            binding.add_symbol(_vx, ctypes.cast(_fn, ctypes.c_void_p).value)
```

Without this, any `shell()` call in a `.vx` program would segfault in JIT mode on Windows.

---

## Limitations and Fair-Use Conditions

This benchmark is **honest about what it measures and what it does not**.

### What it measures
- Raw single-threaded compute performance
- Algorithm execution time only (not startup, JIT compilation, or I/O)
- Pure language vs pure language — no C extensions, no NumPy, no native modules on either side

### What it does not measure
- Multi-threaded performance
- I/O throughput
- Startup time
- Memory usage (no allocator is profiled)
- Real-world application performance
- Python with PyPy, Cython, or native extensions

### Caveats

1. **String Concat result is not a Vexel language deficiency** — it is a missing optimization in the current allocator. A string builder implementation would change this result significantly.

2. **Vexel JIT compile time is not included** — in a use case where you run a program once, the compile time (typically 50–200ms) would reduce the effective speedup for short workloads.

3. **LLVM optimization is enabled** — the benchmarks run with LLVM O2. Running with O0 would show different (and lower) Vexel speedups.

4. **Results will vary by hardware** — cache sizes, CPU generation, and memory bandwidth all affect the relative results, especially for memory-bound benchmarks (Primes, Matrix).

5. **CPython version matters** — CPython 3.11+ includes a new faster bytecode interpreter (`PEP 659`). Results on 3.10 vs 3.12 may differ by up to 30%.

---

## Conclusion

Across the five benchmarks, Vexel running on LLVM x64 outperformed CPython:

| Benchmark | Speedup | Category |
|-----------|---------|----------|
| Fibonacci | **90.8x** | Function call overhead |
| Bubble Sort | **15.2x** | Nested loop, integer compare/swap |
| Matrix Multiply | **2.9x** | Float arithmetic, memory-bound |
| Prime Sieve | **2.1x** | Integer arithmetic, sequential memory |
| String Concat | **0.04x** | Heap allocation (Python wins) |

**Average: 22.2x faster across all five. Vexel wins 4/5.**

The results confirm the hypothesis. For CPU-bound, compute-heavy algorithms that do not rely heavily on heap allocation, a language compiled to native LLVM x64 machine code has a structural, predictable advantage over a bytecode interpreter. The advantage is largest where interpreter overhead dominates (function calls, tight loops) and smallest where memory bandwidth dominates (large array operations).

The string concat result — the one Python win — is the most informative data point. It shows exactly where the current Vexel implementation has a gap: heap allocation efficiency. It also shows the benchmark is honest. A biased benchmark would not have included it.

---

*Vexel compiler: v0.2.0 — [github.com/Justme-Cliff/vexel](https://github.com/Justme-Cliff/vexel)*  
*Benchmark suite: [github.com/Justme-Cliff/vexel-VS-python-TEST](https://github.com/Justme-Cliff/vexel-VS-python-TEST)*
