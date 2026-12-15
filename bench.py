import random
import time

import algorithms


# AI-assisted (Gemini 4 Hydrogen), checked by me
def run_benchmark():
    """Benchmark 500 random lookups across list scan, binary_search, and set."""
    sizes = [1_000, 10_000, 100_000, 1_000_000]
    rng = random.Random(42)
    print(f"{'n':>10} | {'list (ms)':>12} | {'binary_search (ms)':>18} | {'set (ms)':>12}")
    print("-" * 60)

    for n in sizes:
        sorted_list = list(range(n))
        lookup_set = set(sorted_list)
        targets = [rng.randint(0, n * 2 - 1) for _ in range(500)]

        t0 = time.perf_counter()
        for target in targets:
            _ = target in sorted_list
        list_ms = (time.perf_counter() - t0) * 1000

        t0 = time.perf_counter()
        for target in targets:
            algorithms.binary_search(sorted_list, target)
        binary_ms = (time.perf_counter() - t0) * 1000

        t0 = time.perf_counter()
        for target in targets:
            _ = target in lookup_set
        set_ms = (time.perf_counter() - t0) * 1000

        print(f"{n:>10,} | {list_ms:>12.3f} | {binary_ms:>18.3f} | {set_ms:>12.3f}")


if __name__ == "__main__":
    run_benchmark()
