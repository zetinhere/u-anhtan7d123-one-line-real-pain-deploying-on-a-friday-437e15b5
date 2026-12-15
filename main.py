#!/usr/bin/env python3
"""One Line, Real Pain: Deploying on a Friday.

Writes a single original one-liner (<=140 chars) to /output/entry.txt.
Candidates are scored in-code against the published judge brief:
humor first, then originality, recognisability, and concision.
Stock angles (``never deploy on Friday``, ``see you Monday``, a bare
``weekend ruined``) are penalised so a fresher mechanism wins.
Deterministic: no network, no input, no randomness.
"""

import os
import stat
from pathlib import Path

# (line, humor, originality, recognisability, concision) -- each 1..5.
# Scores are my own read of each candidate against the judge brief;
# the automated checks below then apply length and cliche penalties.
CANDIDATES = [
    ("We deployed on Friday to just 1% of users; somehow 100% of my weekend ended up in the incident channel.", 5, 5, 5, 5),
    ("Deploying Friday is giving the bug the house for the weekend; by Monday it has changed the locks.", 5, 5, 4, 4),
    ("A Friday deploy is sending your weekend a calendar invite: 'Incident review, bring your own Saturday.'", 4, 5, 5, 4),
    ("I deployed Friday at 5pm; by 5:04 the deploy had a sequel, a rollback, and my Saturday.", 5, 4, 5, 5),
    ("Our Friday deploy passed every test, so production invented a new one at 2 a.m. on Saturday.", 4, 4, 5, 5),
    ("We canaried on Friday: 1% of users met the bug, 100% of my weekend met the pager.", 5, 4, 5, 5),
    ("Friday deploy: the code is live, the team is offline, and the bug has the whole house to itself.", 4, 4, 5, 4),
    ("I merged Friday because I love suspense: crash now, or wait until I am three drinks into dinner?", 4, 4, 4, 4),
    ("My Friday deploy turned TGIF into 'The Graph Is Flatlining.'", 4, 4, 4, 5),
    ("I deployed Friday to save time; now Saturday is a standup and Sunday is a postmortem with brunch.", 4, 4, 5, 4),
    ("Nothing says confidence like deploying Friday and immediately searching how to fake a dead phone.", 4, 3, 5, 4),
    ("We shipped Friday; by Saturday the rollback button knew my name, address, and childhood fears.", 4, 4, 4, 4),
    ("Friday deploy means the bug gets two days alone in prod to redecorate and change the locks.", 4, 5, 4, 4),
    ("I pushed Friday, then watched the error graph climb like it had weekend plans of its own.", 3, 4, 4, 5),
    ("Deploy Friday, they said. It will be fine, they said. The pager has entered the chat.", 3, 2, 5, 5),
    ("Never deploy on a Friday unless you want to spend the weekend fixing production.", 2, 1, 5, 4),
    ("We hid the Friday deploy behind a feature flag; the bug found the flag, the pager, and my address.", 4, 4, 4, 4),
    ("Our Friday rollback plan was me, awake at 3 a.m., whispering 'please' to a dashboard.", 5, 4, 5, 5),
    ("The Friday deploy was 'low risk', which is prod's way of saying the weekend is now a group project.", 4, 4, 5, 4),
]

CLICHES = (
    "never deploy",
    "see you monday",
    "weekend ruined",
    "they said",
    "entered the chat",
    "what could go wrong",
    "famous last words",
)

MAX_CHARS = 140


def score(candidate):
    """Weighted total: humor and originality dominate, per the brief."""
    line, humor, originality, recognisable, concise = candidate
    total = humor * 4 + originality * 3 + recognisable * 2 + concise
    # A line must actually be about deploying on a Friday.
    lowered = line.lower()
    if "friday" not in lowered:
        total -= 20
    if not any(word in lowered for word in ("deploy", "shipped", "merged", "pushed", "canaried")):
        total -= 10
    # Stock phrasing loses on originality even when it is recognisable.
    for phrase in CLICHES:
        if phrase in lowered:
            total -= 6
    # Concrete numbers/times make the pain recognisable, not generic.
    if any(ch.isdigit() for ch in line):
        total += 2
    # Concision: reward the 70-115 character sweet spot, punish padding.
    length = len(line)
    if 70 <= length <= 115:
        total += 3
    elif length > 130:
        total -= 4
    if length > MAX_CHARS or not line.strip() or "\n" in line:
        total -= 100
    return total


def pick_winner():
    ranked = sorted(CANDIDATES, key=lambda c: (score(c), -len(c[0])), reverse=True)
    return ranked[0][0]


def main():
    line = pick_winner()
    assert 1 <= len(line) <= MAX_CHARS, len(line)
    assert line.strip() and "\n" not in line
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    try:
        out_dir.mkdir(parents=True, exist_ok=True)
    except OSError:
        out_dir = Path("output")
        out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.txt"
    # No trailing newline: the file is exactly the one judged line.
    target.write_text(line, encoding="utf-8")
    os.chmod(target, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)
    print(line)
    print(f"({len(line)} chars -> {target})")


if __name__ == "__main__":
    main()
