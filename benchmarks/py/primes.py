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
