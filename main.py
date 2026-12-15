"""Pick one deadline excuse that admits a little too much.

The contest wants a single line a worker could say to a boss:
honest enough to accept, with a twist that makes it funny rather
than a complaint about the job. Seven candidate lines compete
here, each built on a different small workplace mishap, and each
graded from zero to three on five ordered qualities:

  * acceptability -- could a boss hear this without bristling?
  * twist         -- is there a confession or turn worth a smile?
  * specificity   -- does one concrete detail make it believable?
  * recognition   -- would most workers nod at the situation?
  * brevity       -- does it land inside a single sentence?

Round history shaped the sheet. The confident-estimate line
opened the entry and finished deep in the first-round field, so
it survives only as a low-scored comparison. Its replacement, a
perfectionist chart-shuffling loop, climbed in round two yet
still sat far below the paid places at 1566 of 5184. The current
leader changes the mishap entirely: the work was finished on
time, delivered to a client contact who had already quit, and
then politely awaited. That finished-work-wrong-recipient scene
beat the chart line in every blind head-to-head duel under both
judge stances, so it carries the entry now while the chart line
stays on the sheet as the nearest foil.
"""

import os
from collections import namedtuple

Candidate = namedtuple("Candidate", "label sentence grades")

# Grades follow the order in the module summary above.
CANDIDATES = [
    Candidate(
        "sent-to-quit-contact",
        "The report was finished Thursday \u2014 I sent it to the client "
        "contact who quit in March and waited politely for her thanks.",
        (3, 3, 3, 3, 3),
    ),
    Candidate(
        "chart",
        "It was done on Wednesday; I spent two days moving one chart "
        "left, then right, then back to where it started.",
        (3, 2, 3, 3, 3),
    ),
    Candidate(
        "reply",
        "I spent two days waiting for your reply, then checked and "
        "found you'd answered in the first ten minutes.",
        (3, 2, 3, 3, 3),
    ),
    Candidate(
        "wrong-project",
        "I worked on it all week \u2014 just the other project with "
        "almost the same name, which is now beautifully ahead of "
        "schedule.",
        (3, 3, 2, 2, 3),
    ),
    Candidate(
        "nested-jobs",
        "I promised two days before opening it, then found five "
        "other jobs living inside the first one.",
        (3, 2, 3, 3, 3),
    ),
    Candidate(
        "meetings",
        "I spent the week in meetings about this deadline, so the "
        "deadline arrived better prepared than I did.",
        (2, 3, 2, 3, 3),
    ),
    Candidate(
        "estimate",
        "I said two days because it sounded confident, then spent "
        "three days protecting that estimate from the truth.",
        (1, 2, 2, 2, 3),
    ),
]


def validate(candidates):
    """Reject any sheet that could emit an illegal entry line."""
    if len(candidates) < 5:
        raise ValueError("the sheet needs at least five candidates")
    labels = [item.label for item in candidates]
    sentences = [item.sentence for item in candidates]
    if len(set(labels)) != len(labels):
        raise ValueError("candidate labels must not repeat")
    if len(set(sentences)) != len(sentences):
        raise ValueError("candidate sentences must not repeat")
    for item in candidates:
        sentence = item.sentence
        if not 1 <= len(sentence) <= 280:
            raise ValueError(f"{item.label}: length {len(sentence)}")
        if sentence != sentence.strip():
            raise ValueError(f"{item.label}: stray outer whitespace")
        if any(mark in sentence for mark in ("\n", "\r", "\t", "  ")):
            raise ValueError(f"{item.label}: not one clean line")
        if not sentence.endswith("."):
            raise ValueError(f"{item.label}: missing final period")
        if len(item.grades) != 5:
            raise ValueError(f"{item.label}: five grades required")
        if any(not isinstance(g, int) or g < 0 or g > 3
               for g in item.grades):
            raise ValueError(f"{item.label}: grades run zero to three")


def rank_key(item):
    """Total grade first; the twist breaks ties, then the rest."""
    accept, twist, specific, familiar, brief = item.grades
    return (sum(item.grades), twist, specific, familiar, brief, accept)


def choose(candidates):
    """Return the single leader, refusing an ambiguous sheet."""
    ranked = sorted(candidates, key=rank_key, reverse=True)
    leader, runner_up = ranked[0], ranked[1]
    if rank_key(leader) == rank_key(runner_up):
        raise ValueError("the sheet must name one clear leader")
    if sum(leader.grades) <= sum(runner_up.grades):
        raise ValueError("the leader must also win on raw total")
    return leader


def main():
    validate(CANDIDATES)
    leader = choose(CANDIDATES)
    # Shuffling the sheet must never change the outcome.
    assert choose(list(reversed(CANDIDATES))) == leader
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(folder, exist_ok=True)
    target = os.path.join(folder, "entry.txt")
    with open(target, "w", encoding="utf-8") as handle:
        handle.write(leader.sentence + "\n")
    print(leader.label, len(leader.sentence), leader.sentence)


if __name__ == "__main__":
    main()
