from collections import Counter
import tempfile

from src.processors import process_serial, process_threadpool, process_multiprocessing


SAMPLE = [
    "apple banana apple\n",
    "banana orange\n",
    "apple\n",
]


def write_sample(path):
    with open(path, "w", encoding="utf-8") as f:
        f.writelines(SAMPLE)


def expected_counter():
    return Counter({"apple": 3, "banana": 2, "orange": 1})


def test_all_methods_agree(tmp_path):
    p = tmp_path / "sample.txt"
    write_sample(p)
    exp = expected_counter()

    s_count, s_lines, _ = process_serial(str(p))
    t_count, t_lines, _ = process_threadpool(str(p), workers=2)
    m_count, m_lines, _ = process_multiprocessing(str(p), workers=2)

    assert s_lines == 3
    assert t_lines == 3
    assert m_lines == 3
    assert s_count == exp
    assert t_count == exp
    assert m_count == exp
