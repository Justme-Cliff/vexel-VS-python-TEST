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
