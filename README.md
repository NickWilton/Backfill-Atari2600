https://github.com/user-attachments/assets/c7ec4d0a-a2a9-4222-a06e-163ca266df80

<p align="center">Turn your speakers on, and click the speaker in the player to hear the music!</p>

<p align="center">
  <a href="https://github.com/NickWilton/Backfill-Atari2600/releases/latest"><b>Download the game</b></a> ·
  <a href="print/backfill-manual.pdf"><b>Read the manual</b></a> ·
  <a href="print/backfill-how-it-works.pdf"><b>See how it works</b></a>
</p>

The old boilerworks has been closed for years, but its embers are still glowing. You are Jack, a salvager with a shovel and a sack. Grab every ember and climb out before the robots catch you. Nobody ever told them to stop working.

**Backfill** is a new game for the Atari 2600, inspired by Lode Runner. It has 35 levels, four kinds of enemy and two tunes. It runs on the original console, and nothing on the screen flickers.

## Two places to explore

| The Boilerworks | The Gasworks |
|:---:|:---:|
| <img src="docs/images/boilerworks.gif" width="380" alt="Jack digs a hole in level 3 and a Stoker falls in"> | <img src="docs/images/gasworks.gif" width="380" alt="Jack is chased around level 31"> |
| Hot, orange and full of ladders. | Next door. Colder, and the embers burn blue. |

You go back and forth between them every four levels. Each has its own music.

<p align="center">
  <img src="docs/images/title.png" width="270" alt="The title screen">
  <img src="docs/images/level-09.png" width="270" alt="Level 9">
  <img src="docs/images/level-32.png" width="270" alt="Level 32">
</p>

## How to play

Collect every ember, then climb the ladder that appears and leave by the top of the screen.

| Control | What it does |
|---|---|
| **Joystick** | Run, climb and swing. Pull down to let go of a rope. |
| **Fire** | Dig a hole in front of you. |
| **Down + Fire** | Dig a hole behind you. |

- Jack can fall any distance. He can't jump.
- Holes close after five seconds. Don't be in one.
- A robot in a hole makes a good bridge. Walk across his head.
- When you hear ticking, a hole is about to close.

You start with three lives and get another every four levels.

## Meet the staff

| | Name | What to expect |
|:---:|---|---|
| <img src="docs/images/stoker.png" width="90" alt="A purple robot"> | **Stoker** | A little slower than you. Never gives up. |
| <img src="docs/images/hothead.png" width="90" alt="A red robot"> | **Hothead** | Nearly as fast as you, but hopeless on ladders. |
| <img src="docs/images/watchman.png" width="90" alt="A green robot"> | **Watchman** | Ignores you until you step on his floor. Then run. |
| <img src="docs/images/heavy.png" width="90" alt="A grey robot"> | **Heavy** | Slow, but he is out of a hole in one second flat. |

## Get it running

Download a file from the [latest release](https://github.com/NickWilton/Backfill-Atari2600/releases/latest):

| File | For |
|---|---|
| `backfill.bin` | NTSC consoles (North America, Japan) and emulators |
| `backfill-pal60.bin` | PAL consoles (Europe, Australia) |

**In an emulator:** open the file in [Stella](https://stella-emu.github.io).

**On a console:** use an SD card cartridge that supports the E7 format, and change the end of the file's name to `.e7`.

**On a cartridge of your own:** the box, the labels and the manual are in [`print`](print), ready for the printer. Anyone is welcome to have one made.

<p align="center"><img src="docs/images/box.jpg" width="640" alt="The front and the back of the Backfill box"></p>

The box is the size of Atari's own: 5.5 × 7.5 × 15/16 inches. [`backfill-box.pdf`](print/backfill-box.pdf) is the picture, in CMYK at 600 dpi with a quarter of an inch of bleed. [`backfill-box-die.pdf`](print/backfill-box-die.pdf) shows where to cut (pink), fold (blue) and glue (grey).

Set both difficulty switches to **B** first. The right one on A turns the music off.

With a **SaveKey** or an **AtariVox** in the right port, your best score is still there after you switch off.

> **Runs on real hardware.** Tested on an Atari 2600+, a 2600 Jr and a 4-switch VCS. Thanks to Newbroo Games!
>
> **PAL testers wanted.** If you play it on a PAL console, please [open an issue](https://github.com/NickWilton/Backfill-Atari2600/issues) and say how it went.

## How does it fit?

An Atari 2600 has 128 bytes of memory and no picture memory at all. The program has to draw every line of the screen just as the television gets to it.

- **An NES-sized map, 28 × 14 tiles.** The program changes the background again in the middle of every line. At the tightest spot it has about two processor cycles to spare.
- **No flicker.** The console can show two sprites on a line. Jack always has the first. The robots share the second, so no two of them may ever be on the same row. If one is in another's way, he waits his turn.
- **16 KB, nearly full.** The cartridge has 16,384 bytes of ROM, and 295 of them are free. It also has 2 KB of extra RAM, the same as some M-Network cartridges of the 1980s. There is no processor in it to help.
- **Small levels.** A level is packed into 49 bytes on average. This paragraph is longer.

## Build it yourself

You need [dasm](https://dasm-assembler.github.io) and Python 3.

```sh
make
```

That puts both ROMs in `build`. It takes about a second.

To run the tests, or to use `make play`, you also need the [source of Stella 7.0](https://github.com/stella-emu/stella/releases/tag/7.0), unpacked into `tools/vendor/stella-7.0`. For `make play`, build it there as well. This part has only been used on a Mac.

| Command | What it does |
|---|---|
| `make play` | Play it in Stella |
| `make play LEVEL=6` | Start on level 6 |
| `make test` | Run every test |
| `make critic LEVEL=6` | Have level 6 judged: is it fair, and is it dangerous enough? |
| `make print` | Draw the box, the labels, the manual and the booklet again (needs a Mac with Google Chrome and qpdf) |

The tests play the real game in Stella's core. Every level has a recorded run that has to finish it, and every frame of that run has to be on time.

### Draw your own level

Levels are text files. This is number 32, Lamplighter:

```
..........................^.
..........................^.
..........................^.
......H.....H.....H....H..^.
...W..H..*..H..*..H..*.H..^.
=H===========###============
.H..........=.*.=...........
.H..H.....H.=###=.H....H....
.H..H..*..H.......H.W*.H....
=======###================H=
......=.*.=...............H.
....H.=###=.H....H.....H..H.
.J..H.....*.H..*.H..*..H.WH.
============================
```

| Sign | Tile | Sign | Who or what |
|:---:|---|:---:|---|
| `#` | Brick | `J` | Jack |
| `=` | Bedrock, can't be dug | `*` | Ember |
| `~` | Loose plate, you fall through | `G` | Stoker |
| `H` | Ladder | `R` | Hothead |
| `-` | Rope | `W` | Watchman |
| `^` | Exit ladder | `B` | Heavy |

Change a file in [`levels`](levels), then type `make play LEVEL=32`.

## Credits

Copyright 2026 Nick Wilton. Programmed by Claude, Anthropic's AI model. AI was used for every part of the game: design, code, levels, graphics, music and testing.

Inspired by Lode Runner, the 1983 classic by Douglas E. Smith. Backfill has its own levels, characters and music.

For the real Lode Runner on your 2600, get the officially licensed version by Dionoid, with all 150 original levels, from the [AtariAge Store](https://store.atariage.com/products/lode-runner-atari-2600).

Thanks to Newbroo Games and dwh on the [AtariAge forum](https://forums.atariage.com/topic/396234-backfill-atari-2600-inspired-by-lode-runner/) for their ideas and advice.

[MIT License](LICENSE): play it, copy it, change it, put it on a cartridge.
