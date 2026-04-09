import time

start = time.perf_counter()
for _ in range(3):
    result = ""
    for i in range(50_000):
        result += "x"
    _ = result.find("x")
ms = int((time.perf_counter() - start) * 1000)
print(f"TIME_MS:{ms}")
