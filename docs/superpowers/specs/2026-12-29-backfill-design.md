# Backfill: design

Status: waiting for approval. Nothing is built yet.

Lines marked **(call)** are choices made while writing this, not things Nick asked for. Change any of them.

## Intent

A really good dig-and-trap platform game for the Atari 2600 that pushes the machine to its limits. It should play as tightly as the classic Lode Runner, on a map as big as the NES version's, with no flicker.

Backfill is an original game. It uses the genre's mechanics (run, climb, hang, dig, trap, collect, escape). Its name, characters, art, colours, sounds and every level are its own. No level, sprite or tune is copied or traced from another game.

**Setting (call):** an abandoned boilerworks. Jack is a salvager in a blue hood, digging down through the strata to collect embers. The guards are Stokers, one-eyed boiler robots.

## What Nick decided

- The name: **Backfill**, after the way every hole you dig fills back in. One web search found no game with that name, which is not a trademark check.
- At least 24 levels with steadily increasing difficulty.
- As many tiles as the NES version, taken as 28 columns × 14 rows.
- The whole map on one screen, with no scrolling, looking like the approved mockup.
- No flicker.
- It runs on native hardware with no external processor. This is a hard rule.

## Goals

1. All 28×14 tiles visible at once, at a steady 262 scanlines per frame.
2. No sprite ever skips a frame. This is guaranteed by the game rules, not by luck.
3. Controls that respond on the next frame.
4. 24 or more levels, each proven completable.

## Non-goals

Scrolling, a level editor on the cartridge, two players, saved games, 50 Hz PAL. A PAL60 palette build is a cheap extra if there is room. **(call)**

## Anti-goals

It would be a failure if it flickered, needed a helper chip, dropped tiles to save time, had guards that feel unfair or stupid, or had levels that are padding.

## Approaches considered

| Approach | Trade-off | Outcome |
|---|---|---|
| Plain ROM + extra RAM, all 6507 code | Tightest timing; the 2600 does all the work | **Chosen by Nick** |
| ARM helper cartridge (CDFJ+) | Most headroom, but another processor draws the picture | Ruled out by Nick |
| Scrolling view with bigger tiles | Better animation, but the view jerks in 4-pixel steps | Ruled out by Nick |

**Cartridge format (call): E7.** This is the format Mattel's M-Network used in the 1980s: 16 KB ROM, 2 KB RAM and simple switching logic, with no processor. It fits the "native hardware" rule better than 3E+, which was suggested earlier and is mostly run on modern microcontroller-based cartridges. If 16 KB proves too small, the fallback is another plain ROM+RAM format, never a processor.

Modern flash cartridges contain a microcontroller that imitates the ROM and RAM. The game can run on one that supports E7, but it never asks that chip to do any work.

## The picture

160×192 visible. 14 tile rows × 12 scanlines = 168, plus 24 scanlines for the status bar. The map is centred: playfield blocks 6 to 33, one block per tile.

Each tile row uses the same 12 scanlines:

| Lines | Colour | Lit for |
|---|---|---|
| 0 | cap (light) | stone, bedrock |
| 1 | cream | ladder, rope, bedrock |
| 2, 3 | cap (dark) | stone, bedrock |
| 4 | cream | ladder, bedrock |
| 5, 6 | clay | stone, bedrock, loot |
| 7 | cream | ladder, bedrock, loot |
| 8, 9 | dark clay | stone, bedrock, loot |
| 10 | cream | ladder, bedrock |
| 11 | none | always blank |

The cap colour changes with depth: teal, then blue, then violet.

**Line 11 is blank on purpose.** It is where the guard sprite is moved to the next guard.

### Timing, checked on paper

With the playfield mirrored, 28 centred columns need four background writes per scanline. A normal scanline makes nine writes: four background, one background colour, two sprite shapes and two sprite colours.

- Every write lands inside its allowed window, with 12 of 76 cycles spare.
- The first line of each row also moves the sprites and has 9 spare.
- The tightest point is the right-hand PF2 write, which has about two cycles of freedom.

This assumes table reads never cross a memory page. Milestone 1 must prove it in real code.

### Memory

| | Bytes |
|---|---|
| Background: 7 line patterns × 4 registers × 14 rows | 392 |
| Sprite shapes and colours: 4 × 168 lines | 672 |
| **Needed while drawing** | **1,064** |
| **E7 RAM readable at once (1 KB + 256)** | **1,280** |

The other 768 bytes of cartridge RAM are paged in outside the picture. Game state lives in the console's own 128 bytes, shared with the stack.

## The no-flicker rule

The 2600 has two sprites per scanline. Jack always owns the first. All guards share the second.

- **At most one guard occupies any map row.** A guard between two rows, on a ladder or falling, occupies both.
- A guard reserves a row before entering it. Before stepping off a ledge, it reserves every row down to where it will land.
- If a row is taken, the guard waits or picks another route. It never blocks Jack, who can go anywhere.

As a result guards spread out and cut Jack off instead of bunching up. This is the biggest difference from the genre's usual feel, so milestone 3 tests whether it is fun.

## Game rules

**Jack** runs, climbs ladders, moves hand over hand along ropes and can drop from them. Falling never hurts, but he can't steer while falling.

**Digging** removes the stone tile diagonally below, to one side. It only works on stone, and not if a ladder, rope, loot or guard is in the space above that stone. Jack stands still while he digs. **(call)**

**Holes** stay open for about 5 seconds, then refill one course at a time over the last second, so you can see it coming. **(call)**

**Guards in holes** are stuck for about 3 seconds, then climb out. Jack can run across a trapped guard's head. If the hole closes first, the guard is destroyed and returns at the top when a row is free. If it closes on Jack, he loses a life. **(call)**

**Loot:** guards can pick up one ember each and drop it when trapped. Collecting every ember makes the exit ladder appear, and climbing off the top finishes the level.

**False stone** looks solid but drops you through. It first appears in level 13. **(call)**

**Lives (call):** start with 3, gain one every 4 levels, 9 maximum. Losing one restarts the level.

**Controls (call):** the stick moves. Fire digs in the direction Jack is facing. Down + Fire on flat ground digs behind him, so he can trap a chaser without turning round.

**Switches (call):** Select picks a starting level (1, 5, 9, 13, 17 or 21). Reset starts. Left difficulty sets guard speed. The colour switch pauses.

## Levels

24 original levels, with room for 2 more in the two ROM banks set aside. Each takes about 155 bytes: 147 for the map (3 bits a tile) and 8 for starting positions.

| Levels | Guards | What is new |
|---|---|---|
| 1–4 | 1–2 | running, climbing, ropes, one forced dig |
| 5–8 | 2 | luring guards, loot that needs a two-tile dig |
| 9–12 | 2–3 | bedrock, one-way drops, digging in the right order |
| 13–16 | 3 | false stone, using trapped guards as bridges |
| 17–20 | 3–4 | tight refill timing, loot carried by guards |
| 21–24 | 4 | everything together, long routes with little slack |

After level 24 the game loops with faster guards. **(call)**

Four guards is the target. A fifth is possible if milestone 3 shows spare time.

Every level ships with a recorded set of joystick inputs that completes it. The tests replay them all after every change.

## Sound

Two channels: one for effects, one for footsteps and a low boiler pulse that quickens as holes are about to close. Short original jingles for start, level clear and game over, written for the pitches the 2600 can really play. No music during play. **(call)**

## ROM budget (16 KB, estimates)

| | KB |
|---|---|
| Display code, always present | 1.5 |
| Levels (2 banks) | 4 |
| Game logic and guards (3 banks) | 6 |
| Title, status bar, sprites (1 bank) | 2 |
| Sound (1 bank) | 2 |
| RAM window and switching addresses | 0.5 |

Outside the picture there are about 5,090 cycles per frame. Current guess for the work: 3,300. To hold that, only two guards make a routing decision in any frame.

## If the timing doesn't fit

Give things up in this order:

1. Guards become one colour each instead of banded.
2. Jack becomes one colour.
3. The cap colour stops changing with depth.

Never give up: 28×14 tiles, no flicker, no helper chip.

## Milestones

1. **Test ROM.** This exact screen, Jack moved by the joystick, three guards on fixed paths. Passes if it holds 262 scanlines with no missed writes in every position. **Stop here and review.**
2. **Movement.** Running, climbing, ropes, falling, digging, refilling.
3. **Guards.** Chasing, trapping, carrying loot, the one-per-row rule. **Stop here and playtest.**
4. **A full game loop** with levels 1–4, lives, score, title and sound.
5. **Levels 5–24**, each with its recorded solution.
6. **Polish**, then real hardware.

## Testing

- Assembled with dasm, run in Stella. Neither is installed yet.
- An automated harness runs the ROM and fails on: a frame that isn't 262 scanlines, a late or early background write, two guards in one row, or a level solution that stops working.
- Level data is checked at build time for size, reachable loot and a reachable exit.
- Real hardware needs a console and a cartridge that supports E7.

## Left to the builder

Code layout, table placement, how guards choose routes, exact speeds and timings (tuned by playing), final sprite frames, level layouts and jingles. The title graphic is the usual 48 pixels wide, so the eight letters of BACKFILL get 6 pixels each.

## Open question

What real hardware will this be tested on, if any? It doesn't change the design, but it decides how the final cartridge gets made.
