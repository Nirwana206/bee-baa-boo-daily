"""Which rhymes to make on a day. Standard library only, so the workflow can ask before installing anything.

python -m beebaaboo.plan [--date 2026-12-25] [--style 3d] [--count 1]   prints a JSON list of rhyme ids

plan.json (next to the repo's README) can list the rhymes for a given date; that wins over the rotation.
"""

import argparse
import datetime as dt
import json
import os
import random

from .rhymes import RHYMES, by_id
from .threed import RHYMES_3D

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
MAX_PER_DAY = 10  # YouTube refused the 11th upload in 24 hours; a long video that day counts as one of these
PLAN = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "plan.json")


def pick(day, style="2d", slot=0, count=1):
    """Video number `slot` of `count` made on `day`. The videos of one day are all different while count <= the number
    of rhymes, and the list carries on where the previous day stopped."""
    order = list(RHYMES) if style == "2d" else [by_id(r) for r in RHYMES_3D]
    if not 0 <= slot < count <= len(order):
        raise ValueError(f"slot {slot} of {count}: there are only {len(order)} different videos")
    random.Random(2026).shuffle(order)
    return order[(day.toordinal() * count + slot) % len(order)]


def planned(day, path=PLAN):
    if not os.path.isfile(path):
        return None
    with open(path) as f:
        ids = json.load(f).get(day.isoformat())
    if ids is None:
        return None
    for r in ids:
        by_id(r)  # fails loudly on a typo
    if len(set(ids)) != len(ids):
        raise ValueError(f"plan.json repeats a rhyme on {day}")
    if len(ids) > MAX_PER_DAY:
        raise ValueError(f"plan.json has {len(ids)} videos on {day}; YouTube takes at most {MAX_PER_DAY} a day")
    return list(ids)


def rhymes_for(day, style="3d", count=1, path=PLAN):
    ids = planned(day, path)
    if ids is not None:
        return ids
    return [pick(day, style, k, count)["id"] for k in range(count)]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=None)
    ap.add_argument("--style", default="3d")
    ap.add_argument("--count", type=int, default=1)
    ap.add_argument("--only", default="", help="comma separated rhyme ids to make instead of the plan")
    a = ap.parse_args(argv)
    if a.only:
        ids = [r.strip() for r in a.only.split(",") if r.strip()]
        for r in ids:
            by_id(r)
        if len(set(ids)) != len(ids) or not 0 < len(ids) <= MAX_PER_DAY:
            raise SystemExit(f"--only needs 1 to {MAX_PER_DAY} different rhymes")
        print(json.dumps(ids))
        return 0
    day = dt.date.fromisoformat(a.date) if a.date else dt.datetime.now(IST).date()
    print(json.dumps(rhymes_for(day, a.style, a.count)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
