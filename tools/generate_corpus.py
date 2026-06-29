import argparse
import random

SENTS = [
    "This is a sample sentence for benchmarking.",
    "Parallel processing can improve throughput for CPU-bound tasks.",
    "I love Python and building reproducible experiments.",
    "The quick brown fox jumps over the lazy dog.",
    "Data processing at scale needs careful measurement.",
]


def generate(path: str, lines: int):
    with open(path, "w", encoding="utf-8") as f:
        for _ in range(lines):
            f.write(random.choice(SENTS) + "\n")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("path")
    p.add_argument("--lines", type=int, default=1000)
    args = p.parse_args()
    generate(args.path, args.lines)


if __name__ == "__main__":
    main()
