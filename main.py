"""The Honest Excuse: one line to a boss for missing a deadline.

The brief asks for an excuse that is slightly too honest: funny,
not a complaint. Candidates are scored 0-3 against the ordered
judge criteria:

  C1  boss-acceptable honest excuse
  C2  funny twist / confession
  C3  honest, specific and small
  C4  relatable working week
  C5  one line

Mechanism families, one candidate each: finished work sent to a
departed contact, perfectionism chart-loop, reply already answered,
wrong project with a similar name, nested hidden jobs, meetings
about the deadline, and protecting a confident estimate.

Revision note: the R1 estimate line ranked 2454/3886, so it is kept
only as a scored foil. The chart line carried R2 and ranked
1566/5184, so it too is demoted to a foil. The new family --
finished work sent to a departed contact, then politely waiting
for thanks -- won both blind duel stances 32/32 and 32/32 against
the chart line and now carries the entry.
"""

import os

# (name, text, (C1, C2, C3, C4, C5)) -- scores are 0..3 per criterion.
LINES = [
    (
        "sent-to-quit-contact",
        "The report was finished Thursday \u2014 I sent it to the client "
        "contact who quit in March and waited politely for her thanks.",
        (3, 3, 3, 3, 3),
    ),
    (
        "chart",
        "It was done on Wednesday; I spent two days moving one chart "
        "left, then right, then back to where it started.",
        (3, 2, 3, 3, 3),
    ),
    (
        "reply",
        "I spent two days waiting for your reply, then checked and "
        "found you'd answered in the first ten minutes.",
        (3, 2, 3, 3, 3),
    ),
    (
        "wrong-project",
        "I worked on it all week \u2014 just the other project with "
        "almost the same name, which is now beautifully ahead of "
        "schedule.",
        (3, 3, 2, 2, 3),
    ),
    (
        "nested-jobs",
        "I promised two days before opening it, then found five "
        "other jobs living inside the first one.",
        (3, 2, 3, 3, 3),
    ),
    (
        "meetings",
        "I spent the week in meetings about this deadline, so the "
        "deadline arrived better prepared than I did.",
        (2, 3, 2, 3, 3),
    ),
    (
        "estimate",
        "I said two days because it sounded confident, then spent "
        "three days protecting that estimate from the truth.",
        (1, 2, 2, 2, 3),
    ),
]


def check_legal(lines):
    """Every candidate must be a legal one-line entry."""
    assert len(lines) >= 5, "need at least five candidates"
    names = [name for name, _, _ in lines]
    texts = [text for _, text, _ in lines]
    assert len(set(names)) == len(names), "candidate names must be unique"
    assert len(set(texts)) == len(texts), "candidate texts must be unique"
    for name, text, scores in lines:
        assert 1 <= len(text) <= 280, (name, len(text))
        assert text == text.strip(), (name, "leading/trailing whitespace")
        assert "\n" not in text and "\r" not in text, (name, "not one line")
        # A tab would render as a gap, not a word space, in the entry.
        assert "\t" not in text, (name, "tab character")
        assert "  " not in text, (name, "double space")
        assert text.endswith("."), (name, "must end with a period")
        assert len(scores) == 5, (name, "need five criterion scores")
        for score in scores:
            assert isinstance(score, int) and 0 <= score <= 3, (name, score)


def ordering(row):
    """Rank key: total first, then C2, C3, C4, C5, and finally C1."""
    _, _, scores = row
    c1, c2, c3, c4, c5 = scores
    return (sum(scores), c2, c3, c4, c5, c1)


def pick(lines):
    """Deterministic winner; ties at the top ordering are an error.

    Candidates sharing the best ordering key are sorted by name so
    the check itself is order-independent, then rejected: the sheet
    must name one clear winner, never a coin flip.
    """
    best = max(ordering(row) for row in lines)
    tied = sorted(row for row in lines if ordering(row) == best)
    assert len(tied) == 1, [name for name, _, _ in tied]
    return tied[0]


def run():
    check_legal(LINES)
    winner = pick(LINES)
    # Input order must not matter.
    assert pick(list(reversed(LINES))) == winner
    # The winner must also lead on raw total, not only on tie-breaks.
    totals = sorted((sum(scores) for _, _, scores in LINES), reverse=True)
    assert totals[0] > totals[1], totals

    name, text, _ = winner
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8") as fh:
        fh.write(text + "\n")
    print(name, len(text), text)


if __name__ == "__main__":
    run()
