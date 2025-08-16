"""Small, dependency-free CSV helpers so `main.py` can run without pandas.
"""
import csv
from typing import Iterator, Tuple


def count_rows(path: str) -> int:
    """Return number of data rows (excluding header if present)."""
    with open(path, newline='', encoding='utf-8') as f:
        sniffer = csv.Sniffer()
        sample = f.read(2048)
        f.seek(0)
        has_header = False
        try:
            has_header = sniffer.has_header(sample)
        except Exception:
            has_header = False
        reader = csv.reader(f)
        rows = list(reader)
        if not rows:
            return 0
        return len(rows) - (1 if has_header else 0)


def iter_rows(path: str) -> Iterator[Tuple[str, ...]]:
    """Yield rows from CSV as tuples (includes header as first row)."""
    with open(path, newline='', encoding='utf-8') as f:
        reader = csv.reader(f)
        for row in reader:
            yield tuple(row)
