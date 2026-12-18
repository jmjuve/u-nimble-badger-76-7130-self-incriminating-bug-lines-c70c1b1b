"""Self-incriminating bug-report subject line, chosen by scoring candidates.

The joke only works if three things land in one breath: the reporter
confesses, the damage is specific, and the requested fix is really a
request to be rescued from themselves.  So instead of hard-coding a
line, this module fields a small slate of candidates, scores each one
on those ingredients, and writes the winner to /output/entry.txt.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Candidate:
    """One possible subject line plus how it scores on the joke's parts."""

    text: str
    confession: int    # 0-10: how plainly the reporter admits fault
    specificity: int   # 0-10: concrete embarrassing detail, not vague panic
    consequence: int   # 0-10: how irreversible / career-shaped the damage is
    rescue_plea: int   # 0-10: asks support to undo the reporter, not the bug


# The field: each line is a different flavour of self-own.  Generic
# "oops I broke it" entries score low on specificity; the ones where
# the reporter names exactly what they exposed score higher.
FIELD: tuple[Candidate, ...] = (
    Candidate(
        "Bug: the app is broken and it is probably my fault, sorry",
        confession=6, specificity=1, consequence=2, rescue_plea=3,
    ),
    Candidate(
        "P1: I deleted prod, restored it from my photo backup, and now "
        "the homepage proposes to my ex — please roll back me",
        confession=9, specificity=9, consequence=8, rescue_plea=9,
    ),
    Candidate(
        "URGENT: I pushed my password and diary to prod because I "
        "thought .env meant 'everyone, enjoy' — please rotate me",
        confession=10, specificity=8, consequence=9, rescue_plea=8,
    ),
    Candidate(
        "HELP: I screenshared my job-search tabs and 'how to quit' "
        "video to my manager — the bug is my calendar invite",
        confession=9, specificity=9, consequence=9, rescue_plea=6,
    ),
    Candidate(
        "P0: I gave the intern admin, myself a pay cut, and prod a "
        "spa day because I clicked 'Yes to all' — demote the button (me)",
        confession=9, specificity=8, consequence=8, rescue_plea=9,
    ),
    Candidate(
        "URGENT: I marked my own review 'exceeds expectations' in the "
        "CEO's doc because I thought I was anonymous — I was not",
        confession=10, specificity=9, consequence=10, rescue_plea=7,
    ),
)


MAX_CHARS = 200  # hard gate for the entry


def score(candidate: Candidate) -> float:
    """Weight confession and specificity most: they carry the joke.

    Consequence and the rescue plea break ties, and a small brevity
    bonus rewards lines that land fast in an inbox subject column.
    """
    weighted = (
        candidate.confession * 3
        + candidate.specificity * 3
        + candidate.consequence * 2
        + candidate.rescue_plea * 2
    )
    brevity_bonus = max(0, MAX_CHARS - len(candidate.text)) / 100
    return weighted + brevity_bonus


def eligible(candidate: Candidate) -> bool:
    """A line must fit the gate and actually incriminate its reporter."""
    return (
        1 <= len(candidate.text) <= MAX_CHARS
        and candidate.confession >= 8
        and "\n" not in candidate.text
    )


def winner(field: tuple[Candidate, ...] = FIELD) -> Candidate:
    """Return the highest-scoring eligible candidate from the field."""
    contenders = [c for c in field if eligible(c)]
    if not contenders:
        raise ValueError("no eligible self-incriminating line in the field")
    return max(contenders, key=score)



def write_entry(line: str) -> str:
    """Write the winning line to /output/entry.txt, with a local fallback."""
    import os

    try:
        os.makedirs("/output", exist_ok=True)
        path = "/output/entry.txt"
    except OSError:
        os.makedirs("output", exist_ok=True)
        path = os.path.join("output", "entry.txt")
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(line)
    return path


def main() -> None:
    champion = winner()
    assert len(champion.text) <= MAX_CHARS, "winner exceeds the char gate"
    write_entry(champion.text)


if __name__ == "__main__":
    main()
