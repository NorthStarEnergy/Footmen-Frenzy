"""Regenerate the heads-up lookup with NorthStar's hand evaluator, outside WC3."""
import argparse
import json
import random
import sys
from collections import defaultdict
from pathlib import Path


def sample(package, deals):
    sys.path.insert(0, str(package))
    from poker_study.sampled_solver import seven_rank
    from poker_study.cards import DECK

    rng = random.Random(79943)
    results = defaultdict(lambda: [0, 0])
    for _ in range(deals):
        cards = rng.sample(DECK, 9)
        hole, other, board = cards[:2], cards[2:4], cards[4:]
        hero = seven_rank(hole + board)
        villain = seven_rank(other + board)
        payout = int(hero >= villain) + int(hero > villain)
        ranks = '23456789TJQKA'
        a, b = [ranks.index(c[0]) + 2 for c in hole]
        for n in (3, 4, 5):
            visible = board[:n]
            br = {ranks.index(c[0]) + 2 for c in visible}
            matched = max([r for r in (a, b) if a == b or r in br], default=0)
            group = 2 if matched >= max(br) else int(matched > 0)
            if n == 5 and hero == seven_rank(board):
                group = 3
            allr = br | {a, b}
            if 14 in allr:
                allr.add(1)
            if 14 in br:
                br.add(1)
            draw = n < 5 and (any(sum(c[1] == s for c in hole + visible) == 4
                                  for s in {c[1] for c in hole}) or
                              any(len(w & allr) == 4 and len(w & br) < 4
                                  for w in (set(range(i, i + 5)) for i in range(1, 11))))
            category = hero[0] if n == 5 else seven_rank(hole + visible)[0]
            for key in ((n, category), (n, category, group),
                        (n, category, group, int(draw), int(max(a, b) >= 12))):
                row = results[key]
                row[0] += payout
                row[1] += 1

    rows = []
    for n in (3, 4, 5):
        row = []
        for category in range(9):
            points, count = results[n, category]
            base = points / (2 * count) if count else 0.99
            for group in range(4):
                points, count = results[n, category, group]
                prior = (points / 2 + 24 * base) / (count + 24)
                for draw in range(2):
                    for high in range(2):
                        points, count = results[n, category, group, draw, high]
                        row.append(round(100 * (points / 2 + 20 * prior) / (count + 20)))
        rows.append(row)
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('package', type=Path, help='Directory containing poker_study')
    parser.add_argument('--deals', type=int, default=300000)
    args = parser.parse_args()
    rows = sample(args.package, args.deals)
    Path(__file__).with_name('equity.json').write_text(json.dumps(rows, separators=(',', ':')) + '\n')
