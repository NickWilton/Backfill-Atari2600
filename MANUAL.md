# Backfill

*An original game for the Atari 2600. 35 levels, one screen each, nothing flickers.*

The old boilerworks has been shut for years, but the embers in its walls are still warm. Jack, a salvager in a blue hood, has come to collect them. The Stokers, the one-eyed robots who used to feed the furnaces, have never been told to stop working.

Next door is the Gasworks, where it is colder and the embers burn blue. Jack's way leads through both, four levels at a time: levels 1–4 in the boilerworks, 5–8 in the Gasworks, 9–12 back in the boilerworks, and so on. The rules are the same in both, but each has its own music. On the way from one to the other the lights go out behind him and come on ahead of him; press Fire if you can't wait.

## Playing

Plug a joystick into the left port. The right one can hold a SaveKey for the best score (see Scoring). Collect every ember. When the last one is in Jack's bag an exit ladder appears: climb off the top of the screen to finish the level.

| | |
|---|---|
| **Stick** | Run, climb ladders, cross ropes. Down lets go of a rope. |
| **Fire** | Dig a hole beside Jack's feet, on the side he is facing. |
| **Down + Fire** | Dig on the side behind him, without turning round. |

A level doesn't start until you move, so take your time to look at it. Jack waves so you can find him. When the exit opens the music speeds up: time to go.

**Holes** close again after five seconds. Listen for the ticking just before. A Stoker who falls into one is stuck for about three seconds (a Heavy for much less), and you can walk across his head. If the hole closes on him he is destroyed, and a new one drops in at the top, on the other side of the screen from Jack. If it closes on Jack, you lose a life.

## The Stokers

They never share a row: when one is in another's way he paces up and down until the way is free. There are four kinds, and the title shows them all, in this order from the top:

| | |
|---|---|
| **Stoker** (purple) | The ordinary kind. A little slower than Jack. |
| **Hothead** (red, from level 5) | Runs almost as fast as Jack but is slow on ladders. Climb to lose him. |
| **Watchman** (green, from level 6) | Walks up and down his own floor and ignores you, until you step onto it. Then he charges, faster than Jack can run. Get off his floor. |
| **Heavy** (grey, from level 7) | Slow, but out of a hole in exactly one second. |

Stokers and Hotheads pick up embers they walk over, one each, and drop them when they fall into a hole. Embers are too hot to hold for long: after about eight seconds he puts his down on the next free piece of floor, and can't take another for about four. One who is carrying an ember glows with it: his belly is golden in the boilerworks and ice blue in the Gasworks. A Watchman knocked off his floor hunts you like the others until he is back on it.

## What things are

- **Brick** can be dug, but only if the space above it is clear: no ember, ladder, rope or Stoker. Every hole you dig fills back in. A dull clunk means Jack can't dig there.
- **Bedrock**, the solid striped blocks, can't be dug.
- **Ladders** and **ropes** hold you up. You can fall any distance without harm.
- **Loose plates** look like brick but drop you straight through. Look closely: they are a little thinner, with the bottom line missing. They start at level 14.

## The switches

| | |
|---|---|
| **Reset** | On the title: start. During a game, or when it is over: start again on the level where that game began |
| **Select** | On the title: choose the first level (1, 5, 9, 13, 17, 21, 25, 29 or 33); without it a game starts on level 1. During a game: back to the title |
| **Left difficulty** | A: faster Stokers. B: normal |
| **Right difficulty** | A: no music, only sounds. B: normal |
| **Colour / B·W** | B·W pauses the game |

## Scoring

An ember is worth 25 points, a destroyed Stoker 50, a finished level 250. After 99999 the first digit goes on with letters: A0000 is 100,000. The order is A C E F H L M N P Q R S T. Letters that look like digits are left out. The highest score is T9999. You start with three lives and get another every four levels, up to nine. Finish level 35 and the boiler goes out at last. Enjoy the view, then press Fire: it all begins again with faster Stokers, and you keep your score. The letter in front of the level says which round you are in: L01 is the first level of the first round, M01 of the second, and so on through N, P, Q, R and S to T, the eighth. The Stokers get about 4% faster each round. In round 7 they are as fast as Jack, and in round 8 faster. After that they stay that way. The title shows your last game and the best one (HI) in turn: the level reached and the score. Only games that start on level 1 can be the best. When your last life is gone, the game tells you how far you made it and the best anyone has done. Press Fire for the title.

The best is forgotten when you switch the console off, unless there is a **SaveKey** or an **AtariVox** in the right port. Plug it in before you switch the console on. The best score and its level are then saved at the end of every game from level 1 that beats them, also one you leave with Select or Reset.

## Hardware

A 16 KB cartridge with 2 KB of extra RAM in the E7 format (used by M-Network in the 1980s). There is no helper processor: the console does all the work. In Stella, choose bankswitch type E7 if it isn't recognised by itself.

There are two versions of the same game. They differ only in their colour numbers:

| | |
|---|---|
| `backfill.bin` | NTSC consoles (North America, Japan) |
| `backfill-pal60.bin` | PAL consoles (Europe, Australia). The picture is 60 Hz, so the game runs at full speed; the television has to accept that, and most do. |

To play on a real console with an SD card cartridge, copy the right file to the card and give its name the ending `.e7`.
