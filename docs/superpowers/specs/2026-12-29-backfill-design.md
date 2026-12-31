# Backfill: design

Status: approved and built. Sections marked "during step 9" were added while the levels were being made.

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
| 5, 6 | clay | stone, bedrock |
| 7 | cream | ladder, bedrock, loot |
| 8, 9 | dark clay | stone, bedrock, loot |
| 10 | cream | ladder, bedrock |
| 11 | none | always blank |

The cap colour changes with depth: teal, then blue, then violet.

An ember is a dark coal with a glowing top **(Nick, after 2.0)**. Until 2.0 it was lit on lines 5 and 6 too. Changed to set it apart from the gold in Dionoid's licensed Lode Runner for the 2600.

Those are the colours of the boilerworks. Every four levels the game moves to the Gasworks or back **(Nick, after 1.1)**, with the same lines in other colours: white for cream, blues for clay, and caps of white, ice blue and violet. The drawing code reads them from cartridge RAM, where the loader puts them. See `2026-12-30-gasworks-design.md`.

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
- A guard who has to wait paces up and down, as near to Jack as he can get, and turns about once a second. Standing still looked like hesitation **(Nick, after 1.0)**. Pacing over six columns **(call)**.
- Every guard's plan must be looked at every few frames, however busy the level is. In 1.0 the second and the fourth guard could stand for seconds with somewhere to go; `test_no_guard_is_left_standing_with_somewhere_to_go` watches for it.

As a result guards spread out and cut Jack off instead of bunching up. This is the biggest difference from the genre's usual feel, so milestone 3 tests whether it is fun.

## Game rules

**Jack** runs, climbs ladders, moves hand over hand along ropes and can drop from them. Falling never hurts, but he can't steer while falling.

**Before the first move** nothing happens and Jack waves both arms, so he is easy to find. He doesn't blink, because that would look like flicker. **(call)**

**Digging** removes the stone tile diagonally below, to one side. It only works on stone, and not if a ladder, rope, loot or guard is in the space above that stone. Jack stands still while he digs. **(call)** If there is something solid that he can't dig, Fire makes a dull clunk **(Nick, after 1.1)**. In the air, over an open hole or where the hidden exit will be it stays silent **(call)**.

**Holes** stay open for about 5 seconds, then refill one course at a time over the last second, so you can see it coming. **(call)**

**Guards in holes** are stuck for about 3 seconds, then climb out. Jack can run across a trapped guard's head. If the hole closes first, the guard is destroyed and returns at the top when a row is free, in the half of the screen Jack isn't in **(Nick, after step 10)** and at least 10 columns from him **(call)**. If it closes on Jack, he loses a life. **(call)**

**Kinds of guard (Nick, during step 9; the details are calls).** All follow the same rules and share the same sprite, so the no-flicker rule still holds. Each has his own colours.

| | First seen | Running | Climbing | Different because |
|---|---|---|---|---|
| Stoker, purple | 1 | 13 frames a tile | 13 frames a row | |
| Hothead, red | 5 | 10.5 (Jack: 10) | 26 | lose him on a ladder |
| Watchman, green | 6 | 13, charging 8 **(Nick: faster than the Hothead)** | 13 | walks his own floor from end to end, and charges when Jack is on it with nothing in between. Off his floor he hunts like a Stoker |
| Heavy, grey | 7 | 19 | 18 | out of a hole, climb included, in exactly 1 second **(Nick)** instead of a little over 3 |

Only Stokers and Hotheads pick up embers: the memory the picture is drawn from has room for six sets of guard colours, not eight. A Watchman keeps his row for good, so he also keeps the other guards from passing. No level puts one on the top two rows, where destroyed guards come back.

**Loot:** guards can pick up one ember each and drop it when trapped. An ember is too hot to hold for long **(Nick, after 1.1)**: after 7 to 8 seconds a guard puts it down on the next free floor he comes to, not on a ladder, a rope or another ember, and his hands need 3 to 4 seconds before he takes another. So a Stoker who can't get to Jack no longer keeps an ember out of reach for good. Collecting every ember makes the exit ladder appear, and climbing off the top finishes the level.

**False stone** looks solid but drops you through. It is drawn without the bottom line of a brick, so that a careful player can spot it: when it looked exactly like brick, falling through seemed like a bug **(Nick, after 1.0)**. It first appears in level 14. **(call)**

**Lives (call):** start with 3, gain one every 4 levels, 9 maximum. Losing one restarts the level. The title shows the last score and the best since power-on in turn.

**Controls (call):** the stick moves. Fire digs in the direction Jack is facing. Down + Fire on flat ground digs behind him, so he can trap a chaser without turning round.

**Switches (call):** Select picks a starting level (1, 5, 9, 13, 17 or 21). Reset starts. Left difficulty sets guard speed, right difficulty turns the theme off. The colour switch pauses.

## Levels

24 original levels. They are packed: the tile above and the tile to the left say most of the time what comes next, so a level is only a list of where the best guess is wrong. Then one bit says whether the second best is right, as it is two times out of three. A level takes 49 bytes on average instead of 157. `tools/build_levels.py` explains the format. A level loads in 17 black frames, each with work cut to fit; the last one also sets up the game, and every one has at least 1,000 cycles to spare at any moment of the music. Several have solid ground to dig through and not just ledges. **(Nick, during step 9)**

| Levels | Guards | What is new |
|---|---|---|
| 1–4 | 1–2 | running, climbing, ropes, one forced dig |
| 5–8 | 2 | the Hothead, the Watchman and the Heavy, one level each; luring guards, loot that needs a two-tile dig |
| 9–12 | 2–3 | bedrock, one-way drops, digging in the right order |
| 13–16 | 3 | false stone, using trapped guards as bridges |
| 17–20 | 3–4 | tight refill timing, loot carried by guards |
| 21–24 | 4 | everything together, long routes with little slack |

After the last level the game loops with faster guards. The status bar's letter counts the rounds: L, M, N, P, Q, R, S, T. Guards run at 75, 80, 84, 88, 92, 96, 100 and 104% of Jack's speed, and stay at that. Round 5 has to be possible. An ember is worth 25 points, a guard 50, a level 250. After 99999 the first digit goes on with letters: A, C, E, F, H, then those of the rounds, up to T9999 (229,999). With 35 levels and 6 to 7 guards a level that lasts into round 8. Letters that look like digits (B, D, G, I, O) are left out, and S, T, Q and E are drawn so that they don't look like 5, 7, 0 and 6. **(Nick, 2026-12-31)**

Four guards is the target. A fifth is possible if milestone 3 shows spare time.

Every level ships with a recorded set of joystick inputs that completes it. The tests replay them all after every change.

## Sound

An original chiptune theme plays all the time, on the title and in play. **(Nick, during step 9)** The console has two channels. One is the theme's melody and nothing else. The other plays its bass and drums, and the effects on top of them. A short tick warns when a hole is about to close. Jack lands with a thud after a fall of three rows or more, deeper after a longer one. When the exit opens the theme goes from 112 to 149 beats a minute. It plays on while a level loads. The theme stops while Jack is caught and for the level-clear and game-over tunes, then starts from the top. It is in A minor, because those are the notes the 2600 can play in tune. The Gasworks has a second one, a slower-moving music box in E minor at the same tempo **(Nick chose it from two)**. The right difficulty switch turns it off; footsteps and a boiler pulse that quickens before a hole closes take its place. **(call)**

## When the game is over

**(Nick, after 1.1)** After the last life a black screen says, in the status bar's small letters, *You made it to level n* and the score, and below that the high score and the level it was reached on, in the colour of the place's embers. It stays for 17 seconds or until Fire, Reset or Select. Fire only counts once the tune is over, because Jack may still have been digging, and leads to the title, not straight into a new game.

- The high score and its level last until the power goes off. A game that was given up counts too. With the same score the later round and level count. Only games that start on level 1 count (see 2026-12-30-savekey-design.md).
- The levels of later rounds have the letter of the round, as on the status bar: M02 is level 2 of the second round.
- A line has room for 12 characters, so the sentence takes two lines.
- `text.asm` draws any such screen from a list of lines in `build_art.py`. Another line costs 14 bytes.

## ROM budget (16 KB, estimates)

| | KB |
|---|---|
| Display code, always present | 1.5 |
| Levels (1 bank, a third of it free: room for 35) | 2 |
| The notes of both themes, the ending and the screens of text (1 bank, 0.25 KB of it free) | 2 |
| Game logic and guards (3 banks) | 6 |
| Title, status bar, sprites (1 bank) | 2 |
| Level loader and unpacker, sound, and the crossing between the two places (1 bank, nearly full) | 2 |
| RAM window and switching addresses | 0.5 |

Outside the picture there are about 5,850 cycles per frame. Measured in play, the fixed work takes about 3,000 on average, and the guards' thinking uses what is left. Tripling the time in an emulator made them no livelier than looking at every plan in turn did, so thinking time is not what limits them.

## If the timing doesn't fit

Give things up in this order:

1. Guards become one colour each instead of banded.
2. Jack becomes one colour.
3. The cap colour stops changing with depth.

Never give up: 28×14 tiles, no flicker, no helper chip.

## PAL

Nick's consoles are PAL, so there is a second ROM, `backfill-pal60.bin`: the same code with PAL colour numbers and still 262 lines at 60 Hz. A true 50 Hz version would run a sixth slower or need every speed changed. **(call)**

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

**The title (Nick asked for a new one with more kinds of Stoker, after step 10; the scene is a call):** a slice of the boilerworks in the game's own bricks, ladders and embers. At the top Jack digs, watches and cheers while the bricks close over a Stoker. Below, a Hothead, a Watchman and a Heavy walk up and down a floor each, each at his own speed. The Hothead carries an ember on the way back.

**The ending (Nick, after step 10; the details are calls):** after level 24 the title's scene comes back with the last hole closed and Jack cheering. The boiler goes out: darkness climbs the floors line by line in about five seconds, and each Stoker grinds to a halt and turns cold and grey when it reaches him. Then "YOU DID IT!" takes turns with the score in the status bar. Fire goes on to level 1 with faster Stokers and the score kept, but not before the scene is over; Reset and Select work as in the game. `make play ENDING=1` shows it straight away.

## Open question

What real hardware will this be tested on, if any? It doesn't change the design, but it decides how the final cartridge gets made.
