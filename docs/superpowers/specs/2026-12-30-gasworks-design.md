# The Gasworks: a second look and a second tune

*Built as described here. Decisions by Nick are marked; the rest are Claude's calls, open to change.*

## Why

Twenty-four levels in one set of colours, to one tune, feel like one place. A second look and tune tell the player they have got somewhere, before the design tool redoes the levels and adds more. **(Nick: an alternative theme with a different chiptune, before the design tool.)**

## What the player gets

- **A second place, the Gasworks (Nick's choice of three):** white, ice blue and violet floors, white ladders and ropes. Its embers burn blue, like gas flames. Their coal, and with it the bottom edge of the bricks, is sky blue, the colour a Stoker glows in **(Nick, after 2.0: the dark blue did not stand out)**. Jack and the Stokers look the same everywhere, so nobody has to learn them again. The one exception: a Stoker who carries an ember glows in its colour, so in the Gasworks his lamp and belly are ice blue **(Nick)**.
- **It changes every four levels:** boilerworks 1–4, 9–12 and 17–20; Gasworks 5–8, 13–16 and 21–24, and on in the same way if there are more levels. That is also when Jack gets an extra life.
- **A crossing between the two, about four and a half seconds (Nick: the change was too abrupt).** When Jack has climbed out, the old place goes dark in half a second. After the level-clear tune the words *Arriving at the Gasworks* or *Entering the Boilerworks* (Nick's) stand on the black screen in the colour of the new place's flames while its tune begins, for just under two seconds or until Fire is pressed. Then the new place lights up from the bottom, floor by floor, and last the ladders, embers and bricks. Only then can the level start. A new game begins the same way, without the going dark, so that the first place is introduced too **(Nick, later)**: a button that is still down from starting the game doesn't skip the words. Not when a life is lost: there the level is simply there.
- **Its own tune, *Pilot Light* (Nick's choice of two):** a music box in the dark, at the theme's tempo but sparser and eerier. It starts from the top when a level in the other place loads. The title and the ending keep the look and the tune they have.
- Everything else about sound stays: the drums and bass make way for effects, the tune speeds up when the exit opens, and the right difficulty switch turns it off.

Not in this step: new levels, new rules ("too hot to hold"), new sprites, a third place.

## How: ways considered

| | Trade-off | |
|---|---|---|
| **Colours read from cartridge RAM** | The loader writes 33 colours a level. No new drawing code, and 14 bytes come free in the bank that is full | **chosen** |
| A second copy of the drawing code | About 570 bytes in a bank with 1 byte free | impossible |
| Only change the floor tops | Less work, but it still looks like the boilerworks | too timid |

The colours of bricks, ladders and ropes (5 bytes) go into an unused gap of RAM page 0. The two tables of floor-top colours (28 bytes) go into `ROWBUF`, which only the loader uses. **Tried in a throwaway copy:** boilerworks levels are identical to today's, frame by frame, the Gasworks matches the mock-up, and every frame has 262 lines.

The notes of both tunes are in bank 5, with the code that looks up the next two. The bank switches in place, without using the stack, which has 2 bytes to spare. The rest of the sound code is shared and stays in bank 0. *(Changed while building: the first idea was a second copy of the look-up, for the second tune only. One copy for both is smaller, and gives bank 0 room.)* The look-up must not take longer than it did in 1.1, or the busiest frames run past their limit: that is why the bar numbers are stored with their digits swapped.

The crossing is in `crossing.asm`. `LIGHT` counts its frames down and `hold` keeps everybody still, so going dark and lighting up are ordinary frames of the game in which only the 33 colours change. The words are one of the screens in `text.asm`, see the main design. In play it costs nothing: not a byte or a cycle of the code that runs then has moved, so all recorded solutions still work. `make play CROSSING=4` shows it without having to finish a level.

## Room

| | Bytes |
|---|---|
| Colours of both places, and choosing them | 95, bank 0 |
| The glow of a Stoker with an ember | 35, bank 3 |
| Notes of both tunes and their look-up | 864, bank 5 |
| The crossing without its words | 35 in bank 2, 12 in bank 6 and about 260 in bank 0 |
| Screens of text: the crossing's words and the end of a game | 760, bank 5 |
| Still free in bank 5 | 251 |
| Still free in bank 0 | 46 (148 in 1.1) |
| Still free in bank 4 | 720 (462 in 1.1) |
| Still free in bank 2 | 2 (52 before the crossing): 15 went to embers that are too hot to hold, and the clocks for that took 37 of the 80 in bank 1. Another rule for Stokers needs room made first |

Levels take 55 bytes each on average (36 to 78), the last eight 63. **There is room for 35 (Nick's number).** The unpacker is in bank 0 now, with the table of guesses and where each level is (2 bytes a level), so bank 4 holds nothing but levels: 720 bytes are free, which is 11 more of the size of the last eight. Whatever doesn't fit there goes to bank 5 by itself. Tried with throwaway cartridges of 35 levels, the eleven biggest twice: all of them load exactly as drawn and can be finished, and the ending follows level 35. With 35 levels bank 0 has 24 bytes left, bank 5 has 251.

## How we know it works

- The picture tests know both looks, on NTSC and PAL. PAL needs its own numbers for the seven new colours.
- The music tests run on both tunes: in tune within 20 cents, in time with four guards moving, no gaps, the right one on every level, also after losing a life, after the ending and when starting at level 5 with Select.
- The timing tests and all recorded solutions. The loader and the drawing code change, the game's rules don't, so the recordings should still work; any that don't are solved again.

## Left to the builder

The exact PAL colours, where in the loader the colours are written, and small changes to notes that sound wrong in play.
