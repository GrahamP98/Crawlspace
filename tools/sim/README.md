# Balance bots

Headless bot runs of `index.html` for balance testing. Each run is one full game. The bot presses the same functions the buttons call, and it only knows what a player could see: tiles it has seen and enemies it has met or spotted with Pathfinder. Needs Windows PowerShell and Microsoft Edge.

In a fight the bot reads every enemy's intent and plays each option out (Normal or Heavy at each enemy in reach, Block, a potion) 200 times on the same dice, using the game's own rules: stances, Off balance, crits, burning, Swift, Vampiric, Thorns, stuns, Shield Bash, poison and Second Wind. It takes the option that should cost the least HP over the rest of the fight, counting the risk of dying. A plain hit is the default; another option must beat it by 2 HP. A policy with `"tactics": "old"` uses the older rules of thumb instead.

```powershell
cd tools\sim
.\batch.ps1 -Pols A_atk,C_crit,E_scout -W 2 -N 300 -Label today   # 3 builds x 2 workers x 300 runs
.\report.ps1 -Label today -Detail
```

Everything a run makes goes to `%LOCALAPPDATA%\CrawlspaceSim`, outside OneDrive: the browser profiles (`prof`, several GB after a few batches, and safe to delete), the patched game copies (`games`) and the results (`res\<Label>`).

`report.ps1` prints the win rate (with its standard error) for each policy, and the share of runs that die on each floor. `-Detail` adds the killers on each floor, averages, win rates by perk, and win rates by worn enchantment. With 12 workers the bots play about 25 runs a second. Keep workers × policies at 12 or fewer, because with more, some results go missing.

## Files

- `bot.js`: the bot. Its strategy knobs and their defaults are at the top in `DEF`. Once a floor is cleared it walks back to the merchant if it has money to spend, and to an unused campfire before the stairs or the King (it rests below 70% health and trains above; `camp: 'rest'` or `'train'` forces one). It sells the scrolls it has no use for at the merchants.
- `worker.ps1`: one headless Edge on its own port and profile. It plays N runs and writes `res\<Label>\<policy>-<worker>.json` (in the work folder).
- `batch.ps1`: starts the workers. `-Patch name` (or `a+b`) first applies `patches\<name>.txt` to a copy of the game in the work folder's `games\`. A patch file holds literal `find ==> replace` lines, and `index.html` itself is never changed.
- `report.ps1`: sums up a batch.
- `curve.ps1`: the difficulty curve of a batch, with every policy pooled. For each stretch of the run (floor + `N` near half, `F` far half, `G` stairs guard, `B` the Ogre King) it shows how many runs got there, the share that died there, the number of fights, and how much max HP a fight there cost. Then where the gold went. Tune the curve with `STRETCH` in `index.html` (the difficulty director: enemy HP and damage multipliers and a group-size bias for each stretch).
- `foes.ps1`: each enemy kind on each floor, every policy pooled: fights per run, what one of its blows does (in HP and as a share of max HP, misses counted as 0), what a whole fight with it costs, and how many runs it ended. The bot records these in each run's `foe` field (`"Orc@2"`: blows, HP lost, share of max HP, fights, share of max HP those fights cost).
- `policies\`: one JSON file per playstyle.
- `fuzz.js` and `fuzz.ps1`: the bug fuzzer (see below). `worker.ps1` takes `-Script fuzz.js -Var __FUZZ` to run it instead of the bot.
- `rules.js`: rule checks for the bots and the fuzzer (see Rule checks below). `batch.ps1 -Rules` and `fuzz.ps1 -Rules` load it ahead of the script (`worker.ps1 -Extra rules.js`).
- `wins.py`: several batches side by side, one line each (`python wins.py wl_base wl_final`): each policy's win rate with its standard error, and AVG, every policy but `WTr_elite` pooled.
- `journal.py`: reads a play journal from the game (Settings > Save play journal): each run's end, arrivals on each floor, damage per fight by stretch, moves (a Warlock's mana, streaks and likely reactions), enemy blows, elemental enemies met and each run's last fight, turn by turn. `python journal.py <file.json>`.
- `violations.py`, `balance.py`, `tactics.py`: read a batch: the broken rules and the Ogre King's freezes; the balance picture by policy; a Warlock's chances and how often he took them. They need Python 3.
- `patches\package-B.txt`: the optional Ogre King change from the 2026-11-13 study. It is not applied to the game.

## Policies

| Policy | Plays |
|---|---|
| `Tr11_survive` | Expert (v3) bot: Second Wind and Vitality first, then Attack. The best strategy found on 2026-11-20; with `Tr03_tank` it is the "elite player" |
| `Tr03_tank` | Expert (v3) bot: Vitality, Second Wind, Antidote; Fortitude gear |
| `WTr_elite` | Warlock, trained on 2026-11-29 (the "elite Warlock"): Second Wind and Vitality first; keeps Fire, Frost and Earth books; drinks between fights below 70% health and buys up to 4 potions. Won 27.3% over 900 games |
| `W_survive`, `W_atk`, `W_avg` | Warlock: Second Wind and Vitality first / Attack first / Attack first with a quicker, sloppier look-ahead (`samples` 10) |
| `W_spells` | Warlock valuing Frost, Lightning and Fire books |
| `R_survive`, `R_atk`, `R_avg` | Ranger: the same three |
| `A_atk` | Attack and Executioner first, fights everything |
| `B_tank` | Vitality, Second Wind, Antidote; Fortitude gear |
| `C_crit` | Focus and Executioner; prefers Swift and Balanced |
| `D_block` | Shield Bash, blocks when it pays; Mending gear |
| `E_scout` | Pathfinder first, fights everything |
| `F_purse` | Tight Purse and redraws; prefers Fortune |
| `G_sustain` | Antidote and Vitality; Mending and Vampiric gear |
| `H_thorns`, `H_fort`, `H_mend` | The same build, with only the armor enchantment changed |
| `A_thorns`, `A_mending`, `A_fort` | `A_atk`, with its armor enchantments set to Thorns, Mending, or Fortitude (`A_fort` also prefers Fortitude drops) |
| `K_amb` | Ambusher first, fights everything |
| `W_flaming`, `W_vampiric`, `W_balanced`, `W_giantslayer`, `W_swift` | The same build, with only the weapon enchantment changed |
| `smart`, `allin` | A casual player: skips dangerous groups / fights everything |
| `rush` | Heads for the stairs as soon as it knows where they are |
| `X_pfskip` | Pathfinder, skipping known dangerous groups |
| `X_redraw`, `X_sw`, `X_scum`, `X_gated` | Exploits: redraw for Attack, take Second Wind early, flee-scout, explore only while healthy |
| `XW_freezelock`, `XW_redraw`, `XW_scum`, `XW_gated` | Warlock exploits, built on `WTr_elite`: keep Water and Frost and value the Deep Freeze fully (freeze the Ogre King every other turn), redraw perk cards, flee-scout, explore only while healthy |
| `XK_flame`, `XK_frost`, `XK_lightning`, `XK_water`, `XK_earth`, `XK_wind` | `WTr_elite` that keeps one element whenever it finds it (the other books by the bot's own ratings): how strong each spell is with good play |
| `neutral` | Values every perk the same. With a head-start patch, it shows how much one perk is worth on its own |
| `nomni` | `neutral`, but it knows where every enemy is: the most map information can be worth |

**Head-start test.** `neutral` starts with two free picks of one perk (Pathfinder, Second Wind and Tight Purse get one, since they can only be taken once), and its win rate is compared with no head start. A perk that adds much more than the others is too strong. The patches are in `patches\headstart\`:

```powershell
.\batch.ps1 -Pols neutral -W 12 -N 50 -Label hs_none
.\batch.ps1 -Pols neutral -W 12 -N 50 -Patch headstart\ambusher -Label hs_ambusher
```

On 2026-11-13, with no head start the bot won 7.7%. With a head start: Attack 24.3%, Vitality 26.7%, Focus 27.8%, Executioner 23.5%, Antidote 27.3%, Shield Bash 22.2%, Tight Purse 26.0%, Ambusher 26.3%, Pathfinder 8.5%, Second Wind 10.7%.

The win-rate target is 7.5–10%.

## Rule checks

`rules.js` checks the game's rules after every bot step (`batch.ps1 -Rules`) or fuzz tap (`fuzz.ps1 -Rules`): the Warlock's Charges, streak and ward, your burn, chill and stun from elemental enemies, his bar (Strike and the Bone Ward always on it, no duplicates, at most five), once-only and elemental perks (an elemental perk dealt only for an element on the bar), bound staffs (and a staff named for an element that has lost it), elemental enemies (only in a Warlock's run, from floor 3, a Burning one never burning, a Frostbound one never chilled or frozen), the ranges of every enemy's chill, soak and burn, and that no log line, spell card, button or perk text reads "undefined", "NaN" or "[object ...]". Each run records what broke in `viol` (with the first time it happened) and, for the bots, the Ogre King's turns and how many of his moves a freeze cost him (`king`). Each bot run also records a Warlock's bound staff (`staffEl`), the elemental enemies it met (`elemMet`) and any in the fight when it died (`deathAsp`).

```powershell
.atch.ps1 -Pols WTr_elite -W 4 -N 150 -Rules -Label hunt1            # the elite Warlock, rules checked
.atch.ps1 -Pols XW_freezelock,XW_gated,XW_redraw,XW_scum -W 2 -N 150 -Rules -Label hunt2   # exploit probes
.uzz.ps1 -W 12 -N 8 -Cls warlock -Rules -Label fzw                   # the fuzzer, Warlock runs only
python violations.py hunt1
python balance.py hunt1
python tactics.py hunt1
```

**The Warlock hunt, 2026-11-29.** About 3,000 bot games with the rules checked (the elite Warlock, the average Warlock bots, the exploit probes and the keep-one-element policies) and 96 fuzz runs (32,426 taps, drawing on): nothing broken, no errors, no stuck runs. Reading the code found one bug, since fixed: a bound staff bought from a merchant lost its element (the rule `staff named for an element but not bound to it` now guards it). Balance: the elite Warlock won 26-27% and the average Warlock bots about 17%. With one element kept: Fire 26.5%, Water 23.5%, Earth 22%, Frost 21%, Lightning 20%, Wind 16.5%. Elemental enemies: about 4 a run, in the fight in about 1 death in 5. No exploit beat normal play: the freeze lock cost the Ogre King twice as many moves (12.6% of his turns) but won no more (25.0% against 26.2%); redrawing 14.7%; flee-scouting 18.0%; exploring only while healthy 30.0% (within the noise of 150 runs).

**The Warlock's curve, 2026-11-30.** About 15,000 bot games (`WTr_elite`, `W_atk`, `W_avg`). At the start the Warlock won 17.4% (elite) and 8.2% (average), but his first two floors cost half what they cost a Knight and floor 5 killed 81% of those who reached it. Single changes all overshot: enemies 10% softer on floors 4-5 doubled the average (17.6%), the Obsidian Staff at 8 power or robes +1 Defense lifted it to about 15-18%. Water at 2 mana changed nothing, and with one element kept the six elements won within noise of each other (Earth 13.7%, Wind 13.3%, Lightning 12.0%, Fire 9.3%), so Lightning and Wind were not buffed. A chilled Troll that can't regenerate was balance-neutral. Adopted: `WL_DMG` (the Warlock's own damage curve, x1.2, 1.2, 1.05, 0.97, 0.95, 0.95): elite 16.8%, average 8.3% at 1,500 games, with floor 5 killing 75% of those who reach it. Tried and not taken (the user's call): starting with one random element, paid for with a steeper curve (elite 16.6%, average 8.6%).

## Bug fuzzer

The bots press only sensible buttons and switch drawing off, so they can't find drawing crashes or odd taps. The fuzzer plays like a careless player instead: it taps random buttons, map spots and enemies through the same path as a real tap, with the game drawing normally and its clock running 6x faster. Each new run is a class picked at random (Knight, Warlock or Ranger; `cls` in the options, or `fuzz.ps1 -Cls`, fixes one). A Warlock that starts on a later floor (and half the others) is given three spells, maybe some elemental perks and a bound staff, so the deep floors see his spells too. Some runs start on a later floor with random gear and enchantments, some resume the last saved run through Continue, and some taps are doubled or made while a turn is still playing out.

After every tap it checks: no uncaught error and nothing fails to draw; health, max health, coins, potions, XP, level and floor are real numbers; health never above max (or at 0 while alive); coins never below 0; potions within the bag; you never stand in a wall; no enemy above its max health; no fight with every enemy down; gear tiers valid; a double tap never pays out twice. Now and then it saves the run and restores it, and the run must come back exactly the same. 400 taps in a row that change nothing count as a soft lock.

```powershell
.\fuzz.ps1 -W 6 -N 10 -Steps 1500 -Label fuzz1     # 6 browsers x 10 runs x 1,500 taps
```

Results go to `res\<Label>\fuzz-<w>.json`, one record per run: `viol` lists every broken rule with the first time it happened (the phase, floor and the last taps before it), and `econ` the most coins any one kind of tap gave. On 2026-11-22: 60 runs, 14,515 taps, nothing broken.

The bot also records what it chose in the situations a good player answers a certain way (`tac` in each run, `situation:choice` -> turns): an enemy Off balance, a big move or Crushing Blow shown, Paw the ground, Shaken, a Snatch, and swings at a guarding, bracing or flitting enemy. A Warlock's turns add his own (`situation:took` when he took the chance): a reaction set up for him (`soakedLightning`, `soakedFrost`, `chilledFire`, `icedEarth`, `burningWind`), a streak one cast from its finisher (`streak2`), his Charges full, an enemy weak to one of his spells (`weakAvail`), and any spell cast at an enemy immune to it (`immuneCast`). On 2026-11-29 the trained Warlock took a Shatter 72% of the time it could, a Deep Freeze 67%, a Conduct 63% and a Thermal Shock 61%.

A Warlock plans one turn ahead: a streak's finisher is played out when his cast sets it off, and what a new setup (a soak, a chill, a freeze, a Charge, a streak one cast short) leaves for his next turn is credited at `setupKeep` (default 0.7), the chance he follows it up. He only casts what his mana pays for, and his estimate of the rest of a fight mixes his elements with Strikes (which give mana back) by the mana he has left, so spending now has a cost later.
