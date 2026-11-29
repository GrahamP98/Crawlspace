# A Warlock's chances in a batch and how often he took them (the bot's tactics tally, `tac` in each run).
#   python tactics.py <Label> [file pattern, e.g. WTr_elite-*]
import json, os, sys, glob, collections
d = os.path.join(os.environ['LOCALAPPDATA'], 'CrawlspaceSim', 'res', sys.argv[1])
pat = sys.argv[2] if len(sys.argv) > 2 else '*'
T = collections.Counter(); runs = 0
for f in glob.glob(os.path.join(d, pat + '.json')):
    data = json.load(open(f, encoding='utf-8'))
    if not isinstance(data, list): continue          # (options.json in a fuzz folder)
    for r in data:
        if not isinstance(r, dict): continue
        runs += 1
        for k, v in (r.get('tac') or {}).items(): T[k] += v
sits = collections.defaultdict(dict)
for k, v in T.items():
    s, c = k.split(':', 1); sits[s][c] = v
print(runs, 'runs')
for s in sorted(sits):
    tot = sum(sits[s].values()); took = sits[s].get('took', 0)
    rest = sorted(((c, v) for c, v in sits[s].items() if c != 'took'), key=lambda x: -x[1])[:5]
    print(f"{s:16} {tot:7}  took {100*took/max(1,tot):5.1f}%   else: " + ', '.join(f"{c} {100*v/tot:.0f}%" for c, v in rest))
