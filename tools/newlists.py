"""Add new unranked "Rank these horse names!" lists to dos-rankings.json.

Names can be reused (Nick, Dec 5), but never next to a name they have already been shown with: no two names in a
new list may have appeared together before in any ranking list or any race field (races 1 to --last-race).
Names in "skip_names" are never used (Nick, Dec 5: only Ornery Gypsy).

  python3 newlists.py --count 20 --last-race 22          # adds 20 lists and saves the file
  python3 newlists.py --count 20 --last-race 22 --dry    # prints them without saving
"""
import argparse, itertools, json, os, random

import dos

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, 'dos-rankings.json')


def race_field(race_id):
    # the same field dos.py draws for --race <id> (seed = id * 7919)
    return [h['name'] for h in dos.make_field(random.Random(race_id * 7919))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--count', type=int, default=20)
    ap.add_argument('--last-race', type=int, required=True, help='highest DOS race ID made so far')
    ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()

    data = json.load(open(PATH))
    lists = data['lists']
    skip = set(data.get('skip_names', []))
    pool = [n for n in dos.names_pool() if n not in skip]

    # races already made keep the field they were shown with (recorded in race_fields); later ones are drawn now
    fields = data.setdefault('race_fields', {})
    for r in range(1, a.last_race + 1):
        fields.setdefault(str(r), race_field(r))
    groups = [l['names'] for l in lists] + [fields[str(r)] for r in range(1, a.last_race + 1)]
    seen = {frozenset(p) for g in groups for p in itertools.combinations(g, 2)}
    shown = {n: 0 for n in pool}
    for l in lists:
        for n in l['names']:
            if n in shown:
                shown[n] += 1

    rnd = random.Random(len(lists) * 101 + a.last_race)
    next_id = max(l['id'] for l in lists) + 1
    added = []
    for _ in range(a.count):
        # Each list gets ONE of the least-shown names, mixed with four names from the rest of the pool (Nick, Dec 5:
        # don't group the same kind of names together), so every name gets its turn without lists of look-alikes.
        low = min(shown.values())
        fresh = [n for n in pool if shown[n] == low]
        others = [n for n in pool if shown[n] != low] or pool
        for _try in range(2000):
            pick = [rnd.choice(fresh)]
            for n in rnd.sample(others, len(others)):
                if n in pick or any(frozenset((n, m)) in seen for m in pick):
                    continue
                pick.append(n)
                if len(pick) == 5:
                    break
            if len(pick) == 5:
                break
        else:
            raise SystemExit('could not build a list with no repeated pairs')
        rnd.shuffle(pick)
        seen |= {frozenset(p) for p in itertools.combinations(pick, 2)}
        for n in pick:
            shown[n] += 1
        entry = {'id': next_id, 'names': pick, 'ranking': None, 'used': None}
        lists.append(entry)
        added.append(entry)
        next_id += 1

    for e in added:
        print(e['id'], ', '.join(e['names']))
    if not a.dry:
        with open(PATH, 'w') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            f.write('\n')
        print(f'saved {len(added)} new lists to dos-rankings.json')


if __name__ == '__main__':
    main()
