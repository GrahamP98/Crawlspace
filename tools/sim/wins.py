# Win rates of several batches side by side, one line each: every policy with its standard error, and AVG = every
# policy but WTr_elite pooled (the 'average Warlock'). Runs with an error or stuck are left out and counted (ERR).
#   python wins.py <Label> [Label ...]
import json, os, sys, glob, collections, math
base = os.path.join(os.environ['LOCALAPPDATA'], 'CrawlspaceSim', 'res')
for lab in sys.argv[1:]:
    R = collections.defaultdict(list)
    for f in glob.glob(os.path.join(base, lab, '*.json')):
        try: data = json.load(open(f, encoding='utf-8'))
        except Exception as e: print(lab, f, 'unreadable', e); continue
        if isinstance(data, list): R[os.path.basename(f).rsplit('-', 1)[0]] += [r for r in data if isinstance(r, dict) and 'won' in r]
    out = []
    avg = []
    for pol, rs in sorted(R.items()):
        ok = [r for r in rs if not r.get('error') and not r.get('stuck')]
        n = len(ok); w = sum(r['won'] for r in ok); p = w / max(1, n)
        err = len(rs) - n
        out.append(f"{pol} {100*p:.1f}%±{100*math.sqrt(p*(1-p)/max(1,n)):.1f} (n{n}{' ERR'+str(err) if err else ''})")
        if pol != 'WTr_elite': avg += ok
    pa = sum(r['won'] for r in avg) / max(1, len(avg))
    print(f"{lab:10s} " + ' | '.join(out) + f" | AVG {100*pa:.1f}%")
