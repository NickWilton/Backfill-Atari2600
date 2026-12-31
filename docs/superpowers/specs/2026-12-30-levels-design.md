# Backfill: 35 levels, redesigned

Status: waiting for Nick's approval. **(Nick)** marks what Nick decided, **(call)** what I propose and Nick can change.

## Why

Nick: "I want to get this perfect. They need to be spot on. Everything should be criticised and reworked as needed." The target is 35 levels **(Nick)** that get steadily harder.

The critique of the 24 levels of 1.1, measured in the real game, found:

- Later levels get crowded, not harder. In levels 17 to 24 a guard is stuck on the wrong row 70% of the time, and 8% when he is alone.
- Difficulty jumps up and down. Level 4 is the second tightest, level 18 is easier than level 3.
- All 24 start Jack on the bottom floor, and 13 are at least 90% mirror images.
- 10 could be finished without digging if nobody were chasing.

Verdict: 9 to keep and polish, 13 to rework, 2 to replace.

## The rule everything rests on

Only one guard fits on a row, and guards move without jumping. So **the order in which guards stand, from top to bottom, never changes**, unless one is destroyed and comes back at the top. It held in 45 test runs without one exception. They can never pass each other, whatever the map looks like.

Two things follow for every map:

1. **A place a guard can get into needs a way up and a way down.** With only a way down, he waits for a floor that the guard below him may never be able to leave. That is what is wrong with the roof on level 4, both islands on level 14 and all of level 20.
2. **Loose plates cut a floor into pieces for guards.** They step off a loose plate but never walk over it, so each piece needs its own way up.

Because the order is fixed, a small program can prove from a drawing whether guards can lock each other in for ever. It takes a few thousandths of a second a level.

Tried on sketches, with the change to the guards below:

| | Stuck on the wrong row | Places where a guard gets to Jack |
|---|---|---|
| Level 4 today | 93% | 25% |
| Level 4 with the roof made part of a bridge | 16% | 75% |
| Level 24 today | 50% | 62% |
| A new map with four guards | 51% | 87% |

With four guards some queueing is normal: one is on Jack's row, the others close in above and below.

## Goals

- 35 levels, one clear idea each, steadily harder.
- Guards that hunt. No guard is ever locked in, unless that is the idea of the level.
- Nothing unfair: no lost embers, no dead ends, no start where hesitating kills.
- Levels that look different from each other.

## Not goals

- New tiles, guards or moves. The bank for guards has 2 bytes left.
- A level editor in the game, or levels drawn by the computer without a person choosing.
- A recorded solution for the faster rounds, as a test. But every level is solved once at the speed of round 5 when it is made: that round has to
  be possible for a perfect player **(Nick, 2026-12-31)**.

It would be a failure if a level passed every check and was still dull. The checks only keep bad levels out. Nick's play decides what is good.

## Approaches

| Approach | For and against | |
|---|---|---|
| Repair: fix the pits, reorder, add 11 | Least work. The sameness and most standoffs stay | |
| **Redesign around one idea each, with a critic** | Most work, and the only one that fixes all findings | **chosen (Nick)** |
| Generate thousands and keep the best | Plenty of variety, few ideas | |

## Guards give way

Today a guard who finds the way towards Jack taken always waits. From now on he may take another way off his floor instead, during one second in four, and once he has set off he sees it through. It costs 16 bytes in bank 3, which leaves 9 free there.

It helps where a map offers another way: level 18 went from 70% to 37% stuck, level 17 only from 27% to 25%. It does nothing where there is none, so the maps still have to follow the rule above. Giving every guard his own second, or twice the time, was no better.

Two faults in this were found and mended on 2026-12-31, after level 16:

- In his free second a guard with no other way strolled off, just when the other one stepped aside. Now he stays by the way he is waiting for, unless he carries an ember, which he can only put down on a floor.
- A look up a long ladder that ran out of time counted as "somebody is there", so guards dithered below ladders that were free: 18 of 100 plans on level 10, 13 on level 15. Now the look goes on in the next frame.

Two guards in each other's way, measured from 64 moments: 35 seconds on average and once over two minutes before, 12 seconds and at most 20 now.

Every recorded solution has to be found again after this change, also for the levels that are replaced later, so that the tests stay whole all the way.

## The critic

`make critic` judges all levels, `make critic LEVEL=4` one. For each it prints what is wrong in words, and writes pictures with the spots marked. A level goes to Nick only when it passes.

| Check | A level passes when | How |
|---|---|---|
| Standoffs | no guard can be locked in for ever | proof from the drawing |
| Hunting | some guard gets to Jack in at least 60% of the places he goes (level 19, which Nick likes, has 62%; levels 4 and 5 have 25% and 43%) | the real game: Jack is moved round the embers, 7 seconds each |
| Dead ends | Jack can still get every ember and the exit from anywhere he can get to | from the drawing, digging allowed |
| Cornered | no floor where a guard can follow Jack has only one way off and nothing to dig **(Nick, level 27)** | from the drawing |
| Embers | none is held for more than 15 seconds, or put down where Jack can't get it | the real game, same tour; where a guard could put one down, from the drawing |
| Fair start | hands off, nobody catches Jack in the first 3 seconds | the real game |
| Its idea is needed | it can't be finished without the thing it is about, from level 3 on also not without digging | digging: proof from the drawing (walking on guards' heads doesn't count). Anything else a level is about: the solver, with that thing taken away. That it gives up is a strong hint, not a proof |
| Danger | within 8 points of its place on the curve below | the real game: how often a pause of 1.5 seconds gets Jack caught |
| Sameness | at most 40% of its pieces are in the same places as in any other level. Symmetrical levels are fine **(Nick, 2026-12-31)** | from the drawing |
| Finishable | a recorded solution | the solver, as today |
| Embers apart | never two side by side: a tile is one dot of the background wide, the least the 2600 can draw, so they look like one long bar **(Nick)** | from the drawing |
| Embers off the walls | never right beside brick or bedrock, for the same reason: they look like more of it. Level 1's chute is the exception, it has to be one tile wide | from the drawing |
| Ropes | none runs over a floor, where nobody could dig below it **(Nick, level 4)** | from the drawing |
| Room | all 35 fit in one bank: 49 bytes a level on average | the packer |

**A better measure of danger.** So far it follows one route, the fastest the solver found. A person takes a safer one. So the solver looks for three routes, one of them keeping away from guards, and the lowest figure counts.

**Calibration.** The critic has to agree with Nick on the levels Nick has judged: 4 and 5 faulty, the sketch for the new level 4 comfortable (danger 30%, against 43% for the old one), 9 mild, 16 hard but possible, 19 good. Each new verdict from Nick is added. If they disagree, the critic is wrong.

**Exceptions** are written in the level's file with a reason, for example that two guards are locked in on purpose, and are always printed.

## The curve

Danger rises from 0% to about 60%. The first level after a change of place is a little easier than the one before, to give a breather and to show the new idea calmly. **(call)**

| Levels | 1–4 | 5–8 | 9–12 | 13–16 | 17–20 | 21–24 | 25–28 | 29–32 | 33–35 |
|---|---|---|---|---|---|---|---|---|---|
| Danger | 0–10 | 8–16 | 14–22 | 20–28 | 26–34 | 32–40 | 38–50 | 44–54 | 52–60 |
| Guards | 1–2 | 2 | 2–3 | 3 | 3–4 | 3–4 | 3–4 | 4, on level 32 three | 4 |

Today's level 16, which Nick found hard but possible, with little room for error, stands at 51%. It becomes level 28. Only the last few are harder.

## The 35 levels

The place changes every four levels, as today. The last three are in the boilerworks. "Was" gives the number today.

| | Name | Was | The one idea |
|---|---|---|---|
| | **Boilerworks: learning** | | |
| 1 | Cold Start | 1, polish | Run, climb, and one ember in a chute, where a hole is the obvious answer and carries Jack on along his way |
| 2 | Rope Walk | 2, polish | Ropes, and letting go of them |
| 3 | The Vault | 3, polish | Dig into solid brick, and out of it again |
| 4 | Twin Stacks | 4, rework | Two towers joined by a rope at the top and a bridge below, and a box under the bridge to break out of at the right moment |
| | **Gasworks: meeting the guards** | | |
| 5 | Backstairs | new | The Hothead: he wins on the flat, so lose him on the stairs, or on a short ladder that leads nowhere: up, and down behind him **(Nick)** |
| 6 | The Lure | 6, polish | The Watchman on the only way up: dig in front of him as he charges, then cross |
| 7 | Lattice | 7, polish | Hardly any floor. The Heavy is out of a hole in a second, so holes are no shelter |
| 8 | Two Deep | 8, polish | A hole two bricks deep needs a start two bricks wide |
| | **Boilerworks: digging is a road** | | |
| 9 | Four Bays | 9, polish | Bedrock pits that you can only leave downwards |
| 10 | The Hopper | 5, rework | Everything slides into the funnel, you too. A side door at the bottom, for the guards as well |
| 11 | Coal Chute | 10, rework | Down is quick, up is long. Two ladders, one at each end, so choose |
| 12 | Stepping Stones | 11, rework | Low tunnels: the only way past a Stoker is over his head |
| | **Gasworks: embers that move** | | |
| 13 | Special Delivery | new | Embers in dead ends where you would be cornered. Wait, and a Stoker carries them out |
| 14 | Pipeworks | 19, polish | Ropes, loose plates and no safe floor |
| 15 | Carriers | 17, rework | Every ember lies on a Stoker's way. They are never where you saw them last |
| 16 | Quick Fill | 15, rework | Three layers down, and the bricks don't wait |
| | **Boilerworks: look closely** | | |
| 17 | Loose Floor | 14, rework | Loose plates are the short cuts, and the traps. A rope low over a floor gives some of them away. You need to spot the others |
| 18 | Condenser | 12, rework | Four tubes under a brick roof, with loose plates at the bottom: whoever goes in comes out below. Dig right above the ember, you only fall past it once |
| 19 | Two Keys | new | Two lids on one shelf. The near one opens only the lower chamber, the far one gets you into both. Find the order |
| 20 | Crossways | 13, polish | The most open map: many ways everywhere, for you and for four guards |
| | **Gasworks: plan ahead** | | |
| 21 | The Safe | 18, rework | Two locks to one vault, and this time somebody guards it |
| 22 | One Way Round | new | Drops that make the whole level a single lap. Miss an ember and you go round again |
| 23 | Foundry | 21, rework | A Heavy in the middle who can reach both moulds. A short ladder at each side, only to get past the Hothead **(Nick)** |
| 24 | Night Shift | new | Three Watchmen, three floors. Each crossing is a duel |
| | **Boilerworks: use the guards** | | |
| 25 | Sent Upstairs | new | A Stoker holds the lowest floor. Bury him, and he comes back at the top |
| 26 | Pressure Drop | 23, rework | Two guards locked in with the embers |
| 27 | Slow in Front | new | Guards can't pass each other: keep the Heavy between you and the Hothead |
| 28 | Old Workings | 16, rework | Caves, a shaft of loose plates, and little room for error |
| | **Gasworks: everything at once** | | |
| 29 | High Wire | new | Nothing to dig up there. Lead them down first, then climb |
| 30 | Double Bridge | new | One hole is not enough: trap two, one after the other, and cross both |
| 31 | Borrowed Time | new | A guard on every floor, right below you. Open a hole, lure him away, and be back before it closes (replaces a run through holes that Jack can't climb out of) |
| 32 | Lamplighter | new | Three Watchmen on three long floors. Up a short ladder Jack is off their floor, so they calm down and walk past below: from lamp post to lamp post. Replaces Crucible, the easiest level after 16 **(Nick)** |
| | **Boilerworks: the boiler** | | |
| 33 | Firebox | new | Solid ground everywhere. Every road is one you dig, and the middle lies two bricks deep |
| 34 | The Flue | new | Straight up, floor by floor, with all four on your heels |
| 35 | Heart of the Boiler | 24, rework | The big Stoker, with a chamber for each thing you have learned: eyes to drop into, a ladder for a nose, loose plates, ropes, and a sealed throat |

9 polished, 13 reworked, 13 new. Deep Seam (20) and Gantry (22) go.

Every level starts Jack where its idea needs him, not always at the bottom. No map is copied or traced from another game.

If an idea doesn't work once it is built, for example because the solver finds a way around it, I replace it and say so. **(call)**

## How it is built

1. **Guards give way**, with tests, and new recordings for today's 24 levels.
2. **The critic**, tested on today's levels: it must find the faults we know about, and pass the levels Nick likes on hunting, embers and fairness.
3. **The levels, in batches**: 1–4, 5–8, 9–12 and so on, nine in all. For each batch I draw, let the critic judge, redraw until it passes, find solutions, and hand Nick a build and pictures. Nick plays, and what Nick says is put right before the next batch.
4. **The whole**: play through all 35, the ending after level 35, the manual, the title's choice of level up to 33, and room on the cartridge.

The game stays playable in between: new levels take the place of old ones as they are approved, and the number of levels follows by itself.

Each batch is committed once Nick has approved it. **(call)**

## Left to the builder

The exact maps, how the solver keeps away from guards, how the critic's pictures look, and small changes to the limits above if Nick's verdicts show that they are off.
