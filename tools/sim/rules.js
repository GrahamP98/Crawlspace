// Crawlspace rule checks for the bots and the fuzzer (2026-11-29, from the Warlock hunt). Loaded in front of bot.js or
// fuzz.js when a launcher is given -Rules (worker.ps1 -Extra rules.js); both call window.__simRules(V, KS) after every
// bot step or tap. V(kind, msg) records a broken rule; KS (the bot's run counters, or null) gets the Ogre King's turns
// and how many of his moves were lost to a freeze (kingTurns, kingFrozen).
// It checks the Warlock's state (Charges, the streak, the ward, your burn, chill and stun), his bar and perks, bound
// staffs and elemental enemies (only in a Warlock's run, from floor 3, a Burning one never burning, a Frostbound one
// never chilled or frozen), the ranges of every enemy's chill, soak and burn, and that no log line, spell card,
// button or perk text reads "undefined", "NaN" or "[object ...]". For every class, what belongs to the Warlock alone
// must be absent.
window.__simRules = function (V, KS) {
  if (typeof cls !== 'string' || typeof ELEM === 'undefined') return;
  const bad = s => typeof s === 'string' && /undefined|NaN|\[object /.test(s);
  const W = cls === 'warlock';
  if (bad(msg.textContent)) V('text: the log', msg.textContent.slice(-300));
  if (!(Number.isInteger(charges) && charges >= 0 && charges <= ELEM.chargeMax)) V('charges out of range', charges);
  if (!(streak && Number.isInteger(streak.n) && streak.n >= 0 && streak.n < STREAK.need)) V('streak out of range', JSON.stringify(streak));
  else if ((streak.n === 0) !== (streak.el === null)) V('streak element and count disagree', JSON.stringify(streak));
  else if (streak.el !== null && !BOLTS.includes(streak.el)) V('streak bad element', streak.el);
  if (lastEl !== null && !BOLTS.includes(lastEl)) V('lastEl bad', lastEl);
  if (typeof MANA !== 'undefined' && !(Number.isFinite(mana) && mana >= 0 && mana <= MANA.max)) V('mana out of range', mana);
  if (!(ward >= 0 && ward <= Math.max(wardMax, 0))) V('ward out of range', ward + '/' + wardMax);
  if (!(wardWait >= 0 && wardWait <= SPELL.ward.wait)) V('wardWait out of range', wardWait);
  if (!(pburn >= 0 && pburn <= PBURN.turns && Number.isInteger(pburn))) V('your burn out of range', pburn);
  if (!(pchill >= 0 && pchill <= 2)) V('your chill out of range', pchill);
  if (typeof pstun !== 'boolean') V('stun not a boolean', pstun);
  if (stunGuard) V('stunGuard left on', stunGuard);
  if (!W && (pburn || pchill || pstun)) V('elemental status outside a Warlock run', JSON.stringify({cls, pburn, pchill, pstun}));
  if (phase === 'explore' && !current && !over && (pburn || pchill || pstun)) V('elemental status kept after a fight', JSON.stringify({pburn, pchill, pstun}));
  if (W) {
    if (classBar.length > barSize()) V('bar too long', classBar.join());
    if (!classBar.includes('strike') || !classBar.includes('ward')) V('bar lost Strike or the Ward', classBar.join());
    if (new Set(classBar).size !== classBar.length) V('bar has a duplicate', classBar.join());
    for (const id of classBar) if (!ACTION[id] || !(id === 'strike' || id === 'ward' || OPTIONS.warlock.includes(id))) V('bar has a foreign action', id);
    for (const [id, r] of Object.entries(ranks)) if (!(r >= 0 && r <= 2)) V('rank out of range', id + ' ' + r);
    if ((phase === 'fight' || phase === 'choice') && foes.some(f => f.hp > 0)) for (const id of classBar) {
      let e = '', b = '';
      try { e = explainOf(id); b = JSON.stringify(spellSub(id)); } catch (x) { V('card or button throws', id + ': ' + x); continue; }
      if (bad(e) || bad(b)) V('text: a card or button', id + ': ' + e.slice(0, 200) + ' ' + b);
    }
  }
  for (const id of Object.keys(perks)) {
    const P = PERKS[id];
    if (!P) { V('unknown perk', id); continue; }
    if (P.once && perks[id] > 1) V('once-only perk taken twice', id);
    if (P.cls && P.cls !== cls) V('class perk in another class', id + ' ' + cls);
    try { if (bad(P.info(perks[id])) || bad(P.card(perks[id])) || bad(P.brief(perks[id]))) V('text: a perk', id); } catch (x) { V('perk text throws', id + ': ' + x); }
  }
  if (phase === 'level') for (const id of hand) {
    const P = PERKS[id];
    if (P.el && !classBar.includes(P.el)) V('elemental perk dealt for an element not on the bar', id + ' / ' + classBar.join());
    if (P.once && perkN(id)) V('once-only perk dealt again', id);
    if (P.cls && P.cls !== cls) V('class perk dealt to another class', id + ' ' + cls);
  }
  const w = worn.weapon;
  if (w && w.el && (!W || !BOLTS.includes(w.el) || !/ of /.test(w.name))) V('bound staff wrong', JSON.stringify(w));
  if (w && !w.el && W && / of (Embers|Ice|Storms|Tides|Stone|Winds)$/.test(w.name)) V('staff named for an element but not bound to it', JSON.stringify(w));   // (a bought one lost it until ae9075a)
  for (const e of enemies || []) for (const f of e.group || []) {
    if (f.aspect && !W) V('elemental enemy outside a Warlock run', f.name + ' ' + f.aspect + ' ' + cls);
    if (f.aspect && !ASPECT[f.aspect]) V('bad aspect', f.aspect);
    if (f.aspect && floor < ASPECT_FLOOR) V('elemental enemy before floor 3', f.name + ' floor ' + (floor + 1));
  }
  for (const f of foes || []) {
    if (!(f.hp > 0)) continue;
    if (f.aspect === 'burning' && f.burn > 0) V('a Burning enemy is burning', f.name);
    if (f.aspect === 'frostbound' && (f.chill > 0 || f.iced || f.frozen)) V('a Frostbound enemy is chilled or frozen', f.name + ' ' + JSON.stringify({c: f.chill, i: f.iced, fr: f.frozen}));
    if (f.chill && !(f.chill >= 0 && f.chill <= SPELL.frost.turns)) V('chill out of range', f.name + ' ' + f.chill);
    if (f.soak && !(f.soak >= 0 && f.soak <= Math.max(...[].concat(SPELL.water.turns)) + PERK_EL.soak)) V('soak out of range', f.name + ' ' + f.soak);
    if (f.burn > 0 && !(f.burnDmg > 0)) V('burning for nothing', f.name + ' ' + f.burnDmg);
    if (f.burn && !(f.burn >= 0 && f.burn <= 4)) V('burn turns out of range', f.name + ' ' + f.burn);
    // (the Ogre King: each move he lost to a freeze leaves him iced until your next turn ends; and his fight's turns)
    if (f.boss && KS) { KS.kingTurns = (KS.kingTurns || 0) + 1; if (f.iced && !KS._iced) KS.kingFrozen = (KS.kingFrozen || 0) + 1; KS._iced = !!f.iced; }
  }
};
