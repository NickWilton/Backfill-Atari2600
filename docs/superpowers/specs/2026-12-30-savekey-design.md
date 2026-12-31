# SaveKey: the best score survives the power switch

Approved by Nick on 2026-12-30 ("implement SaveKey"), as proposed in the conversation.

## What the player gets

With a SaveKey (or an AtariVox, which has the same memory in it) in the right controller port, the best score and the level it
was reached on are there again the next time. Without one, nothing is different. There is nothing to set up and no message.

Not part of it: saving how far a game has got (Select already offers every fourth level), a table of names, a way to erase the score.

## Approaches

| Approach | For and against | |
|---|---|---|
| AtariAge's i2c include files | Known to work, but 176 bytes for three bytes of data, and somebody else's code in an MIT repository | |
| **Own driver, one routine for both directions** | A byte sent and a byte received are the same nine clocks. Small, and as original as the rest | **chosen** |
| Driver in pieces, spread over the frames of the title | No black frame, but far more code | |

## How it works

- **Where:** bank 5. Loading: once at power-on, before the first picture. Saving: as soon as there is a new best score, in one black
  frame of its own. Every game that ends goes through there: the last life, Select and Reset.
- **What:** nine bytes. The best score as the status bar shows it (two digits of the level, the letter of the round, five of the score) and a check.
  The title shows the level next to HI.
- **Only games from level 1 count** (Nick, 2026-12-30): with Select anybody could collect points on a later level. The title shows the last game
  and the best one in turn, each with its level; Select leaves only the level it chooses on show. Back on the title, a game starts on level 1 again.
- **Only a better score counts,** or the same score in a later round or level: scores end at T9999. The first digit of the score can be a letter (A0000 is 100,000), as its number from 10 to 22. An equal game used to replace the best too. That would write to the key at every power-on.
- **Is it genuine?** The check has to fit and all digits have to be digits. If not, there is no best score yet. A 2600+ says it has a
  key, then answers with anything, and forgets what it is given ([AtariAge](https://forums.atariage.com/topic/359011-could-the-2600-eventually-emulate-atarivox-and-savekey)).
- **The lines:** the clock (pin 4) is driven through SWCHA. The data line (pin 3) is only ever pulled low or let go, through SWACNT. Pins 1
  and 2, where the AtariVox listens for speech, stay inputs, and so does the whole left port. Afterwards everything is an input again.
- **Nobody there:** the first byte isn't acknowledged, and that is the end of it.
- **Stella** plugs in a SaveKey by itself when it sees this code.

## Its place on the key

`KEYADDR` in `src/savekey.asm` is $1F40: page $07D, 64 bytes, of which the game uses nine. It was asked for in Nick's name on 2026-12-31 in the
[registry](https://atariage-community.github.io/savekey-allocation-list/allocations.html) ([pull request 64](https://github.com/atariage-community/savekey-allocation-list/pull/64)).
Until then the game used $3000, in the part that is free for anybody to try things out. A best score from there isn't carried over.
When a release uses the page, its entry in the registry changes from `reserved` to `allocated`.
