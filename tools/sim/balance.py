# A batch's balance picture, by policy: wins, deaths by floor and killers; win rate by perk held, by a Warlock's bound
# staff and by spell on the bar at the end (biased: a run holding a spell it rates low usually found few books);
# elemental enemies met, and those in the fight at death.
#   python balance.py <Label> [policy ...]
# by bound staff, by spell on the bar at the end; elemental enemies met and in the fight at death
import json, os, sys, glob, collections
d = os.path.join(os.environ['LOCALAPPDATA'], 'CrawlspaceSim', 'res', sys.argv[1]); only = sys.argv[2:] or None
R = collections.defaultdict(list)
for f in glob.glob(os.path.join(d, '*.json')):
    pol = os.path.basename(f).rsplit('-', 1)[0]
    if only and pol not in only: continue
    data = json.load(open(f, encoding='utf-8'))
    if not isinstance(data, list): continue          # (options.json in a fuzz folder)
    R[pol] += [r for r in data if isinstance(r, dict) and 'won' in r and 'checks' not in r]   # (bot runs only: a fuzz run has 'checks')
def rate(rs): return f"{100*sum(r['won'] for r in rs)/max(1,len(rs)):5.1f}% ({len(rs)})"
for pol, rs in sorted(R.items()):
    n = len(rs); print(f"\n=== {pol}: {rate(rs)}")
    dead = collections.Counter(r['floor'] for r in rs if not r['won']); print('  deaths by floor', {k: f"{100*v/n:.0f}%" for k, v in sorted(dead.items())})
    print('  killers', collections.Counter(r.get('killer') for r in rs if not r['won']).most_common(8))
    P = collections.defaultdict(list)
    for r in rs:
        for k in (r.get('perks') or {}): P[k].append(r)
    print('  by perk held:', ', '.join(f"{k} {rate(v)}" for k, v in sorted(P.items(), key=lambda x: -len(x[1]))))
    S = collections.defaultdict(list)
    for r in rs: S[r.get('staffEl') or 'none'].append(r)
    print('  by staff:', ', '.join(f"{k} {rate(v)}" for k, v in sorted(S.items())))
    B = collections.defaultdict(list)
    for r in rs:
        for k in set(r.get('bar') or []): B[k].append(r)
    print('  by spell on the bar:', ', '.join(f"{k} {rate(v)}" for k, v in sorted(B.items(), key=lambda x: -len(x[1]))))
    em = [r.get('elemMet', 0) for r in rs]; da = [r for r in rs if not r['won'] and r.get('deathAsp')]
    print(f"  elemental enemies met per run {sum(em)/max(1,n):.1f}; deaths with one in the fight {len(da)} of {sum(1 for r in rs if not r['won'])}:",
          collections.Counter(a.split(':')[1] for r in da for a in r['deathAsp']).most_common())
    print('  died to the flames (your burn):', sum(1 for r in rs if r.get('killer') == 'the flames'))
