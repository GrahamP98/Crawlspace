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
| `neutral` | Values every perk the same. With a head-start patch, it shows how much one perk is worth on its own |
| `nomni` | `neutral`, but it knows where every enemy is: the most map information can be worth |

**Head-start test.** `neutral` starts with two free picks of one perk (Pathfinder, Second Wind and Tight Purse get one, since they can only be taken once), and its win rate is compared with no head start. A perk that adds much more than the others is too strong. The patches are in `patches\headstart\`:

```powershell
.\batch.ps1 -Pols neutral -W 12 -N 50 -Label hs_none
.\batch.ps1 -Pols neutral -W 12 -N 50 -Patch headstart\ambusher -Label hs_ambusher
```

On 2026-11-13, with no head start the bot won 7.7%. With a head start: Attack 24.3%, Vitality 26.7%, Focus 27.8%, Executioner 23.5%, Antidote 27.3%, Shield Bash 22.2%, Tight Purse 26.0%, Ambusher 26.3%, Pathfinder 8.5%, Second Wind 10.7%.

The win-rate target is 7.5–10%.

## Bug fuzzer

The bots press only sensible buttons and switch drawing off, so they can't find drawing crashes or odd taps. The fuzzer plays like a careless player instead: it taps random buttons, map spots and enemies through the same path as a real tap, with the game drawing normally and its clock running 6x faster. Each new run is a class picked at random (Knight, Warlock or Ranger; `cls` in the options fixes one). Some runs start on a later floor with random gear and enchantments, some resume the last saved run through Continue, and some taps are doubled or made while a turn is still playing out.

After every tap it checks: no uncaught error and nothing fails to draw; health, max health, coins, potions, XP, level and floor are real numbers; health never above max (or at 0 while alive); coins never below 0; potions within the bag; you never stand in a wall; no enemy above its max health; no fight with every enemy down; gear tiers valid; a double tap never pays out twice. Now and then it saves the run and restores it, and the run must come back exactly the same. 400 taps in a row that change nothing count as a soft lock.

```powershell
.\fuzz.ps1 -W 6 -N 10 -Steps 1500 -Label fuzz1     # 6 browsers x 10 runs x 1,500 taps
```

Results go to `res\<Label>\fuzz-<w>.json`, one record per run: `viol` lists every broken rule with the first time it happened (the phase, floor and the last taps before it), and `econ` the most coins any one kind of tap gave. On 2026-11-22: 60 runs, 14,515 taps, nothing broken.

The bot also records what it chose in the situations a good player answers a certain way (`tac` in each run, `situation:choice` -> turns): an enemy Off balance, a big move or Crushing Blow shown, Paw the ground, Shaken, a Snatch, and swings at a guarding, bracing or flitting enemy. A Warlock's turns add his own (`situation:took` when he took the chance): a reaction set up for him (`soakedLightning`, `soakedFrost`, `chilledFire`, `icedEarth`, `burningWind`), a streak one cast from its finisher (`streak2`), his Charges full, an enemy weak to one of his spells (`weakAvail`), and any spell cast at an enemy immune to it (`immuneCast`). On 2026-11-29 the trained Warlock took a Shatter 72% of the time it could, a Deep Freeze 67%, a Conduct 63% and a Thermal Shock 61%.

A Warlock plans one turn ahead: a streak's finisher is played out when his cast sets it off, and what a new setup (a soak, a chill, a freeze, a Charge, a streak one cast short) leaves for his next turn is credited at `setupKeep` (default 0.7), the chance he follows it up.
