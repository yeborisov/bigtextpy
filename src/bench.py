import argparse
from time import perf_counter
from collections import Counter

from .processors import (
    process_serial,
    process_multiprocessing,
    process_threadpool,
    process_streaming,
)


def run_benchmark(file: str, method: str, workers: int | None, limit: int | None):
    if method == "serial":
        total, lines, elapsed = process_serial(file, limit=limit)
    elif method == "multiprocessing":
        total, lines, elapsed = process_multiprocessing(file, workers=workers, limit=limit)
    elif method == "threadpool":
        total, lines, elapsed = process_threadpool(file, workers=workers, limit=limit)
    elif method == "streaming":
        start = perf_counter()
        lines = 0
        total = Counter()
        for c in process_streaming(file, limit=limit):
            total.update(c)
            lines += 1
        elapsed = perf_counter() - start
    else:
        raise ValueError("Unknown method")

    print(f"method={method} lines={lines} time={elapsed:.4f}s lines/sec={lines/elapsed if elapsed>0 else 0:.2f}")
    # print a small sample of totals
    if hasattr(total, "most_common"):
        print("top tokens:", total.most_common(10))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--file", required=True)
    p.add_argument("--method", choices=["serial", "multiprocessing", "threadpool", "streaming"], default="serial")
    p.add_argument("--workers", type=int, default=None)
    p.add_argument("--limit", type=int, default=None)
    args = p.parse_args()
    run_benchmark(args.file, args.method, args.workers, args.limit)


if __name__ == "__main__":
    main()
