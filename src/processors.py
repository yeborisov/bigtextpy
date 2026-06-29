from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from multiprocessing import Pool, cpu_count
import time
from typing import Callable, Iterable, Tuple

from .utils import read_lines, tokenize


def default_worker(line: str) -> Counter:
    tokens = tokenize(line)
    return Counter(tokens)


def process_serial(path: str, limit: int | None = None, worker: Callable = default_worker) -> Tuple[Counter, int, float]:
    start = time.perf_counter()
    total = Counter()
    lines = 0
    for line in read_lines(path, limit=limit):
        total.update(worker(line))
        lines += 1
    elapsed = time.perf_counter() - start
    return total, lines, elapsed


def _worker_wrapper(line: str) -> Counter:
    # helper for multiprocessing (must be top-level/pickleable)
    return default_worker(line)


def process_multiprocessing(path: str, workers: int | None = None, limit: int | None = None) -> Tuple[Counter, int, float]:
    if workers is None:
        workers = max(1, cpu_count() - 1)
    start = time.perf_counter()
    total = Counter()
    lines = 0
    with Pool(processes=workers) as p:
        # map in chunks for performance
        for res in p.imap_unordered(_worker_wrapper, read_lines(path, limit=limit), chunksize=100):
            total.update(res)
            lines += 1
    elapsed = time.perf_counter() - start
    return total, lines, elapsed


def process_threadpool(path: str, workers: int | None = None, limit: int | None = None) -> Tuple[Counter, int, float]:
    if workers is None:
        workers = max(2, cpu_count())
    start = time.perf_counter()
    total = Counter()
    lines = 0
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futures = [ex.submit(default_worker, line) for line in read_lines(path, limit=limit)]
        for fut in as_completed(futures):
            total.update(fut.result())
            lines += 1
    elapsed = time.perf_counter() - start
    return total, lines, elapsed


def process_streaming(path: str, limit: int | None = None) -> Iterable[Counter]:
    # streaming returns a generator of per-line counters (no aggregation)
    for line in read_lines(path, limit=limit):
        yield default_worker(line)
