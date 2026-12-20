"""Exercise 00: implement BM25 from scratch. See learning/lessons/00-foundations.md §5."""
import math  # you'll need math.log


def bm25_scores(query: list[str], docs: list[list[str]], k1: float = 1.5, b: float = 0.75) -> list[float]:
    """Return one BM25 score per doc, in the same order as `docs`.

    query and docs are already tokenized (lists of lowercase words).
    Use the IDF from the lesson: ln((N - n + 0.5) / (n + 0.5) + 1). The +1 keeps it positive.
    Each query term counts once, even if the query repeats it.
    """
    raise NotImplementedError("your turn")
