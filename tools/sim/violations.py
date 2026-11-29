# Rule breaks and the Ogre King's freezes in a batch run with -Rules (rules.js), by policy; also the fuzzer's runs.
#   python violations.py <Label>        (results in %LOCALAPPDATA%\CrawlspaceSim\res\<Label>)
import json, os, sys, glob, collections
d = os.path.join(os.environ['LOCALAPPDATA'], 'CrawlspaceSim', 'res', sys.argv[1])
V = collections.defaultdict(list); K = collections.defaultdict(lambda: [0, 0, 0, 0, 0]); runs = collections.Counter(); errs = []
for f in glob.glob(os.path.join(d, '*.json')):
    pol = os.path.basename(f).rsplit('-', 1)[0]
    data = json.load(open(f, encoding='utf-8'))
    if not isinstance(data, list): continue          # (options.json in a fuzz folder)
    for r in data:
        if not isinstance(r, dict): continue
        runs[pol] += 1
        if 'error' in r: errs.append((pol, r['error'][:300])); continue
        if r.get('stuck') or r.get('hung'): errs.append((pol, 'stuck/hung ' + json.dumps(r)[:200])); continue
        for k, v in (r.get('viol') or {}).items(): V[k].append((pol, v))
        kg = r.get('king') or {}
        if kg.get('turns'):
            a = K[pol]; a[0] += 1; a[1] += kg['turns']; a[2] += kg.get('frozen', 0); a[3] += 1 if r.get('won') else 0
print('runs', dict(runs), 'errors/stuck', len(errs))
for p, e in errs[:5]: print('  ERR', p, e)
for k, l in sorted(V.items(), key=lambda x: -len(x[1])):
    print(f"\n== {k}: {len(l)} runs ({collections.Counter(p for p, _ in l).most_common(4)})")
    print('  ', json.dumps(l[0][1].get('first'))[:700])
print('\nOgre King fights: policy, fights, his turns per fight, freezes per fight, share of his turns lost, won')
for p, a in sorted(K.items()):
    print(f"  {p:16} {a[0]:4}  {a[1]/max(1,a[0]):5.1f}  {a[2]/max(1,a[0]):5.2f}  {100*a[2]/max(1,a[1]):5.1f}%  {a[3]}")
