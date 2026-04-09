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
