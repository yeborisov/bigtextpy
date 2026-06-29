import re
from typing import Iterator

_word_re = re.compile(r"\w+", re.UNICODE)


def tokenize(text: str):
    """Return list of lowercase word tokens from text."""
    return _word_re.findall(text.lower())


def read_lines(path: str, limit: int | None = None) -> Iterator[str]:
    """Yield lines from a text file, optionally stopping after `limit` lines."""
    with open(path, "r", encoding="utf-8") as f:
        for i, line in enumerate(f):
            if limit is not None and i >= limit:
                break
            yield line
