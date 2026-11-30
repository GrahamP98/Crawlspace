# Read a play journal (Settings > Save play journal; the format is documented in index.html above JOURNAL_KEY).
#   python journal.py <journal.json>
# Prints each run's end, the arrivals on each floor, damage taken per fight by stretch, the moves used (and for a
# Warlock his mana, streaks and likely reactions), enemy blows by floor, elemental enemies met, and each run's last fight.
import json, sys, collections as C
d = json.load(open(sys.argv[1], encoding='utf-8'))
BOLTS = ['flame', 'frost', 'lightning', 'water', 'earth', 'wind']
ASPECTS = ('Burning ', 'Frostbound ', 'Stormtouched ')
fights = []
print(f"{len(d['runs'])} runs, exported {d.get('exported', '?')}")
for ri, r in enumerate(d['runs']):
    floor, gear, cur = 1, '', None
    for e in r['ev']:
        k = e[0]
        if k == 'F': floor, gear = e[2], e[8]
        elif k == 'B':
            cur = dict(run=ri, cls=r.get('cls', 'knight'), floor=floor, st=e[2], foes=[f[0] for f in e[3]], hp0=e[4], max=e[5], pots0=e[6],
                       staff=gear.split()[0].split(':')[1] if gear else '-', T=[], P=0)
            fights.append(cur)
        elif k == 'T' and cur: cur['T'].append(e)
        elif k == 'P' and cur and e[2]: cur['P'] += 1
    x = next((e for e in r['ev'] if e[0] == 'X'), None)
    arr = [(e[2], f"{e[3]}/{e[4]}", e[5]) for e in r['ev'] if e[0] == 'F']
    camps = [e[2] for e in r['ev'] if e[0] == 'C']
    books = [(e[2], e[3], e[4]) for e in r['ev'] if e[0] == 'L' and str(e[2]).startswith(('Spellbook', 'Kit'))]
    end = ('WON' if x[2] else f"died F{x[4]} to {x[3]} with {x[7]} potions") if x else 'unfinished'
    print(f"\nrun {ri} ({r.get('cls')}): {end}\n  arrivals (floor, hp, potions): {arr}\n  campfires: {camps}" + (f"\n  books (name, before, learned): {books}" if books else ''))

print('\nDAMAGE PER FIGHT (% of max HP) by floor and stretch: N near, F far, G guard, B King')
g = C.defaultdict(list)
for f in fights:
    f['pct'] = 100 * sum(t[8] for t in f['T']) / f['max']
    g[(f['floor'], f['st'][-1])].append(f)
for key in sorted(g):
    L = g[key]; print(f"  {key[0]}{key[1]}: {len(L):3d} fights, {sum(len(x['T']) for x in L) / len(L):4.1f} turns, {sum(x['pct'] for x in L) / len(L):5.1f}%")

mv = C.Counter(t[2] for f in fights for t in f['T'])
print('\nMOVES', mv.most_common())
W = [f for f in fights if f['cls'] == 'warlock']
if W:
    fin = C.Counter(); react = C.Counter(); dry = 0; full = 0; strikes = 0; logged = 0
    for f in W:
        st, prev, hit0 = [None, 0], {}, False
        for t in f['T']:
            kind, tgt = t[2], t[3]
            if len(t) >= 12:                                  # (mana logged since 2026-11-30: before, after)
                logged += 1
                if t[11] == 0: hit0 = True
                if kind == 'strike': strikes += 1; full += t[10] >= 12
            if kind in BOLTS:
                st = [kind, st[1] + 1] if st[0] == kind else [kind, 1]
                if st[1] == 3: fin[kind] += 1; st = [None, 0]
                p = prev.get(tgt)
                if (p, kind) in (('water', 'frost'), ('water', 'lightning'), ('frost', 'flame'), ('frost', 'earth'), ('flame', 'frost'), ('flame', 'wind')): react[f'{p}>{kind}'] += 1
                prev[tgt] = kind
        dry += hit0
    print(f"  Warlock: finishers {dict(fin)}; likely reactions {dict(react)}")
    if logged: print(f"  mana: ran dry in {dry} of {len(W)} fights; Strikes at full mana {full} of {strikes}")
bk = C.defaultdict(lambda: [0, 0, 0, 0])
for f in fights:
    for t in f['T']:
        for b in t[9]:
            x = bk[(f['floor'], b[0])]; x[0] += 1; x[1] += b[2]; x[2] += b[3] == 'c'; x[3] += b[3] == 'm'
print('\nENEMY BLOWS (floor, enemy): blows, avg damage, crit %, miss %')
for key in sorted(bk):
    n, dm, c, m = bk[key]; print(f"  {key}: {n}, {dm / n:.1f}, {100 * c / n:.0f}%, {100 * m / n:.0f}%")
asp = C.Counter(n for f in fights for n in f['foes'] if n.startswith(ASPECTS))
if asp:
    print('\nELEMENTAL ENEMIES met:', dict(asp))
    for f in fights:
        if any(n.startswith(ASPECTS) for n in f['foes']): print(f"  F{f['floor']} {f['foes']}: {f['pct']:.0f}% of max HP")
print('\nLAST FIGHT OF EACH RUN')
for ri in range(len(d['runs'])):
    L = [x for x in fights if x['run'] == ri]
    if not L: continue
    f = L[-1]
    print(f"run {ri}: F{f['floor']} {f['st']} vs {f['foes']} from {f['hp0']}/{f['max']} HP, {f['pots0']} potions ({f['P']} drunk in it)")
    for t in f['T']:
        mana = f" mana {t[10]}->{t[11]}" if len(t) >= 12 else ''
        print(f"    {t[2]:9s} -> {t[3]:16s} hp {t[5]:>4}->{t[6]:<4} dealt {t[7]:>3} took {t[8]:>3}{mana}  {[(b[0], b[1], b[2], b[3]) for b in t[9]]}")
