# Copyright 2026 Olewave, LLC
# SPDX-License-Identifier: Apache-2.0
"""The label-checked boundary F1: does a hit credit the RIGHT boundary?

Every expectation below is worked out in the comment above it, so the file is
the specification of the rule rather than a lock on whatever it happens to
return. A boundary can score only when the units on BOTH sides of it match,
and every boundary of the utterance, the two edges included, is in the
denominator.
"""

from fabench.schema import Interval, Utterance
from fabench.score.core import score_pair
from fabench.score.matched import nw_align
from fabench.score.segmentation import f1_all


def ivs(seq):
    return [Interval(lab, s, e) for lab, s, e in seq]


def utt(words, uid="u"):
    return Utterance(uid, "timit", "read", "s", "", 16000, 1.0,
                     words=words, phones=[])


def _all(gold, hyp, *units, **kw):
    gl, hl = [w.label for w in gold], [w.label for w in hyp]
    return f1_all(gold, hyp, nw_align(gl, hl).matched(gl, hl), *units, **kw)


def test_a_substitution_costs_the_two_boundaries_beside_it():
    """A B C against A X C, times exact. The two edges score, A|B and B|C sit
    beside the wrong word and cannot, and all four are in the denominator on
    each side."""
    gold = ivs([("a", 0.0, 0.5), ("b", 0.5, 1.0), ("c", 1.0, 1.5)])
    hyp = ivs([("a", 0.0, 0.5), ("x", 0.5, 1.0), ("c", 1.0, 1.5)])
    assert _all(gold, hyp) == {"n_gold": 4, "n_hyp": 4, "hits": 2}
    assert _all(gold, gold) == {"n_gold": 4, "n_hyp": 4, "hits": 4}


def test_every_boundary_is_charged_for_the_words_too():
    """A B C D against A Y D, times exact where the words survive. Only the
    two edges and A|B have a matched word on each side, so only they can
    score, and the denominator is all five reference boundaries. A system
    that timed everything it recognized perfectly still cannot reach 1.0."""
    gold = ivs([("a", 0.0, 0.5), ("b", 0.5, 1.0), ("c", 1.0, 1.5), ("d", 1.5, 2.0)])
    hyp = ivs([("a", 0.0, 0.5), ("y", 0.5, 1.5), ("d", 1.5, 2.0)])
    r = _all(gold, hyp)
    assert r == {"n_gold": 5, "n_hyp": 4, "hits": 2}
    assert abs(2 * r["hits"] / (r["n_gold"] + r["n_hyp"]) - 4 / 9) < 1e-12


def test_a_hit_must_lie_within_20_ms():
    """The same words, the inner boundary 25 ms late and the end 15 ms late.
    The end is a hit and the inner boundary is not."""
    gold = ivs([("a", 0.0, 0.5), ("b", 0.5, 1.0)])
    hyp = ivs([("a", 0.0, 0.525), ("b", 0.525, 1.015)])
    assert _all(gold, hyp) == {"n_gold": 3, "n_hyp": 3, "hits": 2}


def test_phones_are_classed_by_their_own_labels():
    """Words A B against A B, both matched, but the phones are a1 a2 b1 b2
    against a1 a2 X b2. Inheriting the words' flags marks every phone matched
    and all five boundaries can score. With the phone alignment's own matched
    sets the two boundaries beside X cannot, which is the rule the word tier
    applies and the one the paper states."""
    gold = ivs([("a", 0.0, 1.0), ("b", 1.0, 2.0)])
    gph = ivs([("a1", 0.0, 0.5), ("a2", 0.5, 1.0), ("b1", 1.0, 1.5), ("b2", 1.5, 2.0)])
    hph = ivs([("a1", 0.0, 0.5), ("a2", 0.5, 1.0), ("x", 1.0, 1.5), ("b2", 1.5, 2.0)])
    assert _all(gold, gold, gph, hph)["hits"] == 5
    gpl, hpl = [u.label for u in gph], [u.label for u in hph]
    pm = nw_align(gpl, hpl).matched(gpl, hpl)
    r = _all(gold, gold, gph, hph, gold_unit_matched={g for g, _ in pm},
             hyp_unit_matched={h for _, h in pm})
    assert r == {"n_gold": 5, "n_hyp": 5, "hits": 3}


def test_word_tier_drops_silence_pseudowords_from_both_sides():
    """Gold is "one two", the hypothesis inserts a "[sil]" between them. A
    pseudo-word is not a word, so it is dropped before the identity check and
    all three boundaries, the 10 ms late inner one included, are credited."""
    gold = utt([Interval("one", 0.10, 0.30), Interval("two", 0.30, 0.60)])
    hyp = utt([Interval("one", 0.10, 0.30), Interval("[sil]", 0.30, 0.31),
               Interval("two", 0.31, 0.60)])
    us = score_pair(gold, hyp, condition="c", aligner="a", mode="A")
    assert us.wbnd_all == {"n_gold": 3, "n_hyp": 3, "hits": 3}


def test_word_tier_substitution_is_charged():
    """A misrecognised third word. Times are exact, but both boundaries
    touching the wrong word lose their credit. This is the Track 2 case the
    paper reports."""
    gold = utt([Interval("one", 0.0, 0.1), Interval("two", 0.1, 0.2),
                Interval("three", 0.2, 0.3), Interval("four", 0.3, 0.4)])
    hyp = utt([Interval("one", 0.0, 0.1), Interval("two", 0.1, 0.2),
               Interval("tree", 0.2, 0.3), Interval("four", 0.3, 0.4)])
    us = score_pair(gold, hyp, condition="c", aligner="a", mode="A")
    assert us.wbnd_all == {"n_gold": 5, "n_hyp": 5, "hits": 3}


def test_a_boundary_is_judged_against_its_own_partner():
    """A B C with B 25 ms long, the system 15 ms late on both edges of B. Each
    inner boundary is 15 ms from its partner, so all four are hits. Closest
    first paired the reference B|C at 25 ms with the system A|B at 15 ms and
    stranded the other two, one hit lost (issue #36)."""
    gold = ivs([("a", -0.1, 0.0), ("b", 0.0, 0.025), ("c", 0.025, 0.1)])
    hyp = ivs([("a", -0.1, 0.015), ("b", 0.015, 0.040), ("c", 0.040, 0.1)])
    assert _all(gold, hyp) == {"n_gold": 4, "n_hyp": 4, "hits": 4}
    assert _all(gold, hyp, pairing="time")["hits"] == 3


def test_a_boundary_of_another_name_never_answers():
    """A B C with B 60 ms long, the system 40 ms late on both edges of B. Both
    inner boundaries miss their partners, so only the two edges are hits.
    Closest first credited the reference B|C at 60 ms against the system A|B
    at 40 ms, a hit the labels do not allow."""
    gold = ivs([("a", -0.1, 0.0), ("b", 0.0, 0.060), ("c", 0.060, 0.2)])
    hyp = ivs([("a", -0.1, 0.040), ("b", 0.040, 0.100), ("c", 0.100, 0.2)])
    assert _all(gold, hyp) == {"n_gold": 4, "n_hyp": 4, "hits": 2}
    assert _all(gold, hyp, pairing="time")["hits"] == 3


def test_an_error_of_exactly_20_ms_is_a_hit():
    """0.13 - 0.11 is 0.020000000000000004 in floats. The TA_TOL_S guard
    counts it within 20 ms, as the word timestamp F1 already does."""
    gold = ivs([("a", 0.0, 0.11), ("b", 0.11, 0.5)])
    hyp = ivs([("a", 0.0, 0.13), ("b", 0.13, 0.5)])
    assert _all(gold, hyp)["hits"] == 3
    assert _all(gold, hyp, pairing="time")["hits"] == 2


def test_phone_partners_come_from_the_phone_alignment():
    """The phone tier takes its partners from unit_pairs. A short phone with a
    steady 15 ms lag scores every boundary, as on the word tier."""
    gold = ivs([("w", -0.1, 0.1)])
    gph = ivs([("a", -0.1, 0.0), ("b", 0.0, 0.025), ("c", 0.025, 0.1)])
    hph = ivs([("a", -0.1, 0.015), ("b", 0.015, 0.040), ("c", 0.040, 0.1)])
    pm = [(0, 0), (1, 1), (2, 2)]
    r = _all(gold, gold, gph, hph, gold_unit_matched={0, 1, 2},
             hyp_unit_matched={0, 1, 2}, unit_pairs=pm)
    assert r == {"n_gold": 4, "n_hyp": 4, "hits": 4}
