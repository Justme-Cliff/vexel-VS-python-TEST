import time

def fib(n):
    if n <= 1: return n
    return fib(n-1) + fib(n-2)

start = time.perf_counter()
for _ in range(5):
    fib(38)
ms = int((time.perf_counter() - start) * 1000)
print(f"TIME_MS:{ms}")
