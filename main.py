import argparse
from collections import Counter
from pathlib import Path
from typing import Optional

from src.bench import run_benchmark
from src.analysis import analyze_sentiment, analyze_emotion
from concurrent.futures import ThreadPoolExecutor, as_completed
from itertools import islice
from collections import Counter as _Counter


def cmd_bench(args: argparse.Namespace):
    run_benchmark(args.file, args.method, args.workers, args.limit)


def cmd_analyze(args: argparse.Namespace):
    p = Path(args.file)
    if not p.exists():
        print(f"File not found: {args.file}")
        return
    total_sent = 0.0
    total_matches = Counter()
    total_emotions = Counter()
    lines = 0
    emotion = getattr(args, "emotion", None)
    show_lines = getattr(args, "show_lines", 0)
    examples = []

    # If workers provided, process file in chunks using ThreadPoolExecutor
    if getattr(args, "workers", None) and args.workers > 0:
        chunk_size = getattr(args, "chunk_size", 256) or 256
        def chunks(file_obj, size):
            while True:
                lines_block = list(islice(file_obj, size))
                if not lines_block:
                    break
                yield lines_block

        with p.open("r", encoding="utf-8") as f:
            with ThreadPoolExecutor(max_workers=args.workers) as ex:
                futures = []
                for block in chunks(f, chunk_size):
                    # submit a block for processing; pass emotion and show_lines via closure
                    futures.append(ex.submit(process_block, block, emotion, show_lines))
                for fut in as_completed(futures):
                    s_sum, matches, emos, cnt, ex_lines = fut.result()
                    total_sent += s_sum
                    total_matches.update(matches)
                    total_emotions.update(emos)
                    lines += cnt
                    # collect examples up to requested
                    if emotion and show_lines:
                        for ln in ex_lines:
                            if len(examples) < show_lines:
                                examples.append(ln)
                    if args.limit and lines >= args.limit:
                        break
    else:
        with p.open("r", encoding="utf-8") as f:
            for line in f:
                lines += 1
                s_score, s_matches = analyze_sentiment(line)
                e_map = analyze_emotion(line)
                total_sent += s_score
                total_matches.update(s_matches)
                total_emotions.update(e_map)
                if emotion and show_lines and emotion in e_map and len(examples) < show_lines:
                    examples.append(line.strip())
                if args.limit and lines >= args.limit:
                    break

    # Print summary
    print(f"file={args.file} lines={lines} total_sentiment={total_sent}")
    print("top sentiment matches:", total_matches.most_common(10))
    print("emotion totals:", total_emotions.most_common())
    if emotion:
        count = dict(total_emotions).get(emotion, 0)
        pct = (count / lines * 100) if lines>0 else 0
        print(f"emotion '{emotion}' present: {count} occurrences ({pct:.4f}% of lines)")
        if show_lines and examples:
            print(f"example lines ({len(examples)}):")
            for ex in examples:
                print(" -", ex)


def process_block(lines_block: list, emotion: str = None, show_lines: int = 0):
    """Process a block (list) of lines and return aggregated results.

    Returns: (sum_score: float, matches: Counter, emotions: Counter, count: int)
    """
    s_sum = 0.0
    matches = _Counter()
    emos = _Counter()
    cnt = 0
    ex_lines = []
    for ln in lines_block:
        s_score, s_matches = analyze_sentiment(ln)
        e_map = analyze_emotion(ln)
        s_sum += s_score
        matches.update(s_matches)
        emos.update(e_map)
        cnt += 1
        if emotion and show_lines and emotion in e_map and len(ex_lines) < show_lines:
            ex_lines.append(ln.strip())
    return s_sum, matches, emos, cnt, ex_lines


def main():
    p = argparse.ArgumentParser(prog="bigtextpy")
    sub = p.add_subparsers(dest="cmd")

    bench = sub.add_parser("bench", help="Run benchmark")
    bench.add_argument("--file", required=True)
    bench.add_argument("--method", choices=["serial", "multiprocessing", "threadpool", "streaming"], default="serial")
    bench.add_argument("--workers", type=int, default=None)
    bench.add_argument("--limit", type=int, default=None)
    bench.set_defaults(func=cmd_bench)

    ana = sub.add_parser("analyze", help="Analyze sentiment and emotions over a file")
    ana.add_argument("--file", required=True)
    ana.add_argument("--limit", type=int, default=None)
    ana.add_argument("--workers", type=int, default=None, help="Number of worker threads to use (0 = serial)")
    ana.add_argument("--chunk-size", type=int, default=256, dest="chunk_size", help="Number of lines per task chunk")
    ana.add_argument("--emotion", type=str, default=None, help="Emotion to check for (e.g. joy, anger)")
    ana.add_argument("--show-lines", type=int, default=0, help="Show up to N example lines that contain the emotion")
    ana.set_defaults(func=cmd_analyze)

    args = p.parse_args()
    if not hasattr(args, "func"):
        p.print_help()
        return
    args.func(args)


if __name__ == "__main__":
    main()
