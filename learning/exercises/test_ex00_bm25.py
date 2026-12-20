import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from ex00_bm25 import bm25_scores  # noqa: E402

D1 = "virtue is a state of character".split()
D2 = "happiness is activity of the soul in accordance with virtue".split()
D3 = "the soul is the form of the body".split()
FILLER = [["filler"] * 10, ["other"] * 10, ["words"] * 10]


def test_rare_term_wins():
    s = bm25_scores(["happiness", "virtue"], [D1, D2, D3])
    assert max(range(3), key=s.__getitem__) == 1


def test_no_query_terms_scores_zero():
    s = bm25_scores(["body"], [D1, D2, D3])
    assert s[0] == 0 and s[1] == 0 and s[2] > 0


def test_idf_matches_lesson():
    # single-word docs: tf=1 and |D|=avgdl, so the score is exactly IDF * (k1+1)/(1+k1) = IDF
    s = bm25_scores(["a"], [["a"], ["b"], ["c"]])
    assert math.isclose(s[0], math.log((3 - 1 + 0.5) / (1 + 0.5) + 1), rel_tol=1e-9)


def test_length_normalization():
    short, long_ = ["virtue", "x"], ["virtue", "x", "y", "z", "w", "v"]
    s = bm25_scores(["virtue"], [short, long_] + FILLER)
    assert s[0] > s[1]


def test_tf_saturates():
    once = ["virtue"] + ["a"] * 9
    ten = ["virtue"] * 10
    s = bm25_scores(["virtue"], [once, ten] + FILLER)
    assert s[0] < s[1] < 3 * s[0]  # more is better, but 10x the count isn't 10x the score


def test_repeated_query_term_counts_once():
    docs = [D1, D2, D3]
    assert bm25_scores(["virtue", "virtue"], docs) == bm25_scores(["virtue"], docs)
