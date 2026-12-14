"""The honest excuse for missing a deadline.

Ordered judge criteria:
  1. An excuse to a boss for missing a deadline, honest enough
     that a boss might accept it.
  2. Funny: a twist, an unexpected confession, or a flat,
     self-aware admission, not a stock line.
  3. Sounds honest: specific and small enough to be true, told
     by someone who has stopped pretending.
  4. Relatable: a working-week situation most people recognise.
  5. Works as one line, landing without a second sentence.

Each candidate comes from a different mechanism family
(perfectionism chart-loop, reply already answered, wrong
project with a similar name, nested hidden jobs, meetings
about the deadline, protecting a confident estimate) and is
scored 0-3 against the five criteria. Round 1 ranked the
estimate line 2454 of 3886: it admits a confident lie and
offers a boss no finished work, so it is re-scored honestly
below. The chart line won both blind duel stances 32/32
against it; the reply and wrong-project lines split the
stances and were eliminated. The deterministic winner is
written as one UTF-8 line to /output/entry.txt for the
sealed scorer.
"""

import os

LINES = [
    ("chart",
     "It was done on Wednesday; I spent two days moving one "
     "chart left, then right, then back to where it started.",
     (3, 3, 3, 3, 3)),
    ("reply",
     "I spent two days waiting for your reply, then checked "
     "and found you'd answered in the first ten minutes.",
     (3, 2, 3, 3, 3)),
    ("wrong-project",
     "I worked on it all week — just the other project with "
     "almost the same name, which is now beautifully ahead "
     "of schedule.",
     (3, 3, 2, 2, 3)),
    ("nested-jobs",
     "I promised two days before opening it, then found five "
     "other jobs living inside the first one.",
     (3, 2, 3, 3, 3)),
    ("meetings",
     "I spent the week in meetings about this deadline, so the "
     "deadline arrived better prepared than I did.",
     (2, 3, 2, 3, 3)),
    ("estimate",
     "I said two days because it sounded confident, then spent "
     "three days protecting that estimate from the truth.",
     (1, 2, 2, 2, 3)),
]


def check_legal(lines):
    """Every candidate must pass the sealed gate on its own."""
    names = [row[0] for row in lines]
    texts = [row[1] for row in lines]
    assert len(lines) >= 5, "need a real field of candidates"
    assert len(set(names)) == len(names), "names must be unique"
    assert len(set(texts)) == len(texts), "texts must be unique"
    for name, text, scores in lines:
        assert 1 <= len(text) <= 280, (name, len(text))
        assert text == text.strip() and text.strip(), name
        assert "\n" not in text and "  " not in text, name
        assert text.endswith("."), name
        assert len(scores) == 5, name
        assert all(isinstance(s, int) and 0 <= s <= 3
                   for s in scores), name
    return True


def ordering(row):
    """Total first, then funny, honest, relatable, one-line."""
    c1, c2, c3, c4, c5 = row[2]
    return (c1 + c2 + c3 + c4 + c5, c2, c3, c4, c5, c1)


def pick(lines):
    check_legal(lines)
    best = max(ordering(row) for row in lines)
    tied = [row for row in lines if ordering(row) == best]
    return sorted(tied, key=lambda row: row[0])[0]


def run():
    winner = pick(LINES)
    # Determinism: input order must never change the outcome.
    assert pick(list(reversed(LINES))) == winner
    totals = sorted((sum(row[2]) for row in LINES), reverse=True)
    # The duel winner must lead the runner-up, no tie at top.
    assert totals[0] > totals[1], totals
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.txt"), "w",
              encoding="utf-8") as handle:
        handle.write(winner[1] + "\n")
    print(winner[0], len(winner[1]), winner[1])


if __name__ == "__main__":
    run()
