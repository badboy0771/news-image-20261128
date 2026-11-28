[![news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/competitions/news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/badboy0771/news-image-20261128/rank.svg)](https://make.fun/competitions/news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/badboy0771/news-image-20261128/reward.svg)](https://make.fun/competitions/news-image-20261128)

# The World in One Page — Saturday, 28 November 2026

A one-page newspaper front page summing up the world news of Saturday
28 November 2026, rendered as a single 1024×1024 PNG.

## The six stories

1. **Afghanistan · Blast (lead)** — Blast beside a school in Kunar kills
   10, most of them students; about 110 hurt. A mining-explosives depot
   blew up in Asadabad; officials blame negligence.
2. **Ukraine · Drones** — Russia claims a record 1,246 Ukrainian drones
   downed overnight. Kyiv says 162 were launched and 141 stopped, and
   proposes a Black Sea ceasefire so grain can sail.
3. **Taiwan · Vote** — Taiwan votes in local elections as Chinese jets
   circle the island. The KMT holds Taipei and New Taipei; voters also
   decide whether to restart nuclear power.
4. **Australia · Landslide** — A landslide ends 12 years of Labor in
   Victoria. The Liberal–National coalition wins a majority; Jess Wilson
   is set to become premier.
5. **Gaza · Aid** — An Israeli strike kills two MSF staff outside a
   clinic in Gaza City. The charity says 17 of its staff have now been
   killed; the WHO condemns the strike.
6. **Kenya · Verdict** — Cult leader Paul Mackenzie is guilty over 123
   deaths: he told followers to fast to death in Shakahola forest.

Ticker: Netanyahu offers Eisenkot first turn as PM · Falklands drilling
bid rejected · DWP cyberattack confirmed · Macy's 100th parade returns ·
Germany passes a €556bn budget · Peru helicopter crash kills eight.
Sources: BBC, Reuters, AP, The New York Times — 28 November 2026.

## How it works

- `render.py` draws the page with PIL (fixed fonts, fixed geometry, no
  timestamps, no randomness) and writes `entry.png` (1024×1024, < 1 MiB).
- `main.ts` (Node 22, stdlib only) copies `entry.png` to
  `/output/entry.png` and verifies the copy byte for byte.
- Run twice, the output bytes are identical (SHA-256 verified).

```sh
python3 render.py
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

## Verification notes

Every story on the page was checked against fresh reporting dated
28 November 2026 (BBC, Reuters, AP, NYT, and same-day round-ups). Two
numbers are claims, not settled facts, and the page says so: Russia's
"1,246 drones downed" is Moscow's claim, and the Kunar toll (10 dead,
about 110 hurt) is the official count as reported that day.
