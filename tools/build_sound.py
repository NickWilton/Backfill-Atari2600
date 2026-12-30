"""Writes build/sound.inc: the sound effects and the short tunes, and build/tunes.inc: the theme of each place.

The 2600 can only play a few pitches, most of them out of tune. The themes are in A minor and E minor because
these notes are all within 20 cents. A = 440 Hz at the console's 31440 Hz sound clock."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Later sounds may interrupt earlier ones. From CAUGHT on, the theme waits until they are over.
# Each note is (tone, volume, pitch, ticks); a tick is two frames.
SOUNDS = {
 'STEP':   [(8, 2, 3, 1)],
 'PULSE':  [(6, 4, 14, 1), (6, 2, 16, 2)],
 'TICK':   [(4, 5, 7, 1), (4, 2, 7, 1)],
 'THUD1':  [(8, 7, 14, 1), (6, 8, 7, 1), (6, 5, 9, 1)],                 # landing after three rows, five, eight
 'THUD2':  [(8, 8, 18, 1), (6, 9, 10, 2), (6, 5, 13, 1)],
 'THUD3':  [(8, 9, 24, 1), (6, 11, 14, 2), (6, 7, 19, 2)],
 'CLUNK':  [(8, 4, 9, 1), (12, 6, 31, 1), (14, 4, 2, 1)],                 # he can't dig there: a soft click and a dull knock
 'DIG':    [(8, 6, 6, 1), (8, 6, 12, 1), (8, 4, 20, 2)],
 'TRAP':   [(12, 6, 12, 1), (12, 6, 16, 1), (12, 5, 21, 1), (12, 4, 27, 2)],
 'EMBER':  [(4, 7, 19, 1), (4, 7, 14, 1), (4, 7, 9, 2), (4, 3, 9, 1)],
 'CRUSH':  [(8, 9, 18, 2), (8, 8, 25, 2), (8, 6, 31, 2), (8, 3, 31, 2)],
 'EXIT':   [(12, 7, 9, 2), (12, 7, 7, 2), (4, 7, 19, 2), (4, 7, 14, 2), (4, 7, 11, 2), (4, 7, 9, 4), (4, 3, 9, 2)],
 'CAUGHT': [(12, 8, 5, 2), (12, 8, 7, 1), (12, 8, 9, 2), (12, 7, 12, 2), (12, 6, 17, 3), (12, 5, 24, 4), (12, 3, 31, 4)],
 'START':  [(12, 7, 11, 5), (12, 0, 0, 1), (12, 7, 11, 2), (12, 7, 9, 3), (12, 7, 7, 3), (12, 7, 9, 3), (12, 7, 11, 3), (12, 7, 5, 6), (12, 3, 5, 3)],
 'START2': [(12, 5, 23, 6), (12, 0, 0, 2), (12, 5, 23, 3), (12, 0, 0, 1), (12, 5, 29, 6), (12, 0, 0, 2), (12, 5, 23, 6), (12, 2, 23, 3)],
 'CLEAR':  [(12, 7, 14, 3), (12, 7, 11, 3), (12, 7, 9, 3), (12, 7, 5, 5), (12, 7, 9, 2), (12, 7, 5, 2), (4, 7, 14, 7), (4, 3, 14, 4)],
 'OVER':   [(12, 7, 7, 6), (12, 7, 9, 6), (12, 7, 11, 6), (12, 7, 14, 6), (12, 7, 15, 8), (12, 4, 15, 5), (12, 2, 15, 5)]}

# ---- the themes -------------------------------------------------------------------------------------
# A bar is 16 steps of 8 frames: 112 beats a minute. "." lets the last note ring.
TONES = [4, 12, 1, 8]                              # square, low square, buzz, noise
VOLUME = [[5, 4, 4, 3, 3, 3, 2, 2], [6, 5, 5, 4, 4, 3, 3, 2], [6, 5, 4, 3, 2, 2, 1, 0], [3, 1, 0, 0, 0, 0, 0, 0]]   # by age in ticks
PITCH = {'A3': (12, 23), 'C4': (12, 19), 'D4': (12, 17), 'E4': (12, 15), 'F4': (12, 14), 'A4': (12, 11), 'B4': (4, 31), 'C5': (4, 29),
         'D5': (12, 8), 'E5': (4, 23), 'G5': (4, 19), 'G#5': (4, 18), 'A5': (4, 17), 'B5': (4, 15), 'D#5': (4, 24), 'C6': (4, 14), 'E6': (4, 11), 'G6': (4, 9),
         'A2': (1, 18), 'B2': (1, 16), 'C3': (1, 15), 'F2': (1, 23), 'F3': (1, 11), 'E3': (12, 31), 'G3': (12, 26), 'G#2': (1, 19), 'D#2': (1, 26),
         'hat': (8, 1), 'snare': (8, 7), 'snare!': (8, 7), 'tom!': (8, 15)}      # "!" is two louder
def groove(low, high): return f'{low} . {high} hat snare! . {low} . {low} . {high} hat snare! . {low} {high}'
# The boilerworks
MELODY = {
 'am':   'A4 . . E5 . . D5 . C5 . D5 . E5 . . .',
 'f':    'A4 . . C5 . . A4 . F4 . A4 . C5 . . .',
 'c':    'C5 . . G5 . . E5 . D5 . E5 . G5 . . .',
 'e':    'B4 . . E5 . . G#5 . B5 . G#5 . E5 . . .',
 'g':    'B4 . . D5 . . G5 . A5 . G5 . D5 . B4 .',
 'home': 'C5 . B4 . A4 . . . A4 . E5 . A5 . . .',
 'Hf':   'C6 . . A5 . . C6 . E6 . . C6 . . A5 .',
 'Hg':   'B5 . . G5 . . B5 . E6 . . B5 . . G5 .',
 'Ham':  'A5 . . E5 . . A5 . C6 . . A5 . . E5 .',
 'He':   'G#5 . . E5 . . G#5 . B5 . A5 . G#5 . E5 .',
 'run':  'A5 . G5 . E5 . D5 . C5 . D5 . E5 . G5 .',
 'top':  'E6 . . . B5 . . . G#5 . B5 . E6 . G6 .',
 'Lam':  'A3 . . E4 . . D4 . C4 . D4 . E4 . . .',
 'Lf':   'F4 . . C4 . . F4 . A4 . F4 . C4 . . .',
 'Lc':   'E4 . . C5 . . A4 . E4 . A4 . C5 . . .',
 'Le':   'E4 . . B4 . . E5 . D5 . B4 . E4 . . .',
 'Aam':  'A4 C5 E5 A5 E5 C5 A4 C5 E5 A5 E5 C5 A4 C5 E5 C5',
 'Af':   'F4 A4 C5 E5 C5 A4 F4 A4 C5 E5 C5 A4 F4 A4 C5 A4',
 'Ac':   'C5 E5 G5 C6 G5 E5 C5 E5 G5 C6 G5 E5 C5 E5 G5 E5',
 'Ag':   'B4 D5 G5 B5 G5 D5 B4 D5 G5 B5 G5 D5 B4 D5 G5 D5',
 'turn': 'E5 . G#5 . B5 . G#5 . E5 . D5 . C5 . B4 .'}
BASS = {'am': groove('A2', 'E3'), 'f': groove('F2', 'C3'), 'c': groove('C3', 'G3'), 'e': groove('E3', 'B2'), 'g': groove('G3', 'B2'),
        'fill': 'E3 . B2 . snare! . E3 . G#2 . snare! . tom! tom! snare! snare!'}
SONG = ('am/am f/f c/c e/e  am/am f/f g/g home/am  Hf/f Hg/g Ham/am He/e  Hf/f Hg/g run/am top/fill '
        'Lam/am Lf/f Lc/am Le/e  am/am f/f g/g home/am  Aam/am Af/f Ac/c Le/e  Aam/am Af/f Ag/g turn/fill')
# The Gasworks: "Pilot Light", a music box in the dark
GAS_MELODY = {
 'em':  'E5 . B4 . G5 . E5 . B5 . G5 . E5 . B4 .',
 'f':   'F4 . C5 . A4 . F4 . E5 . C5 . A4 . C5 .',
 'am':  'A4 . E5 . C5 . A4 . C6 . A5 . E5 . C5 .',
 'b':   'B4 . D#5 . A5 . . . B5 . A5 . D#5 . B4 .',
 'm1':  'B5 . . . . . A5 . G5 . . . E5 . . .',
 'm2':  'A5 . . . . . G5 . E5 . . . C5 . . .',
 'm3':  'C6 . . . . . B5 . A5 . . . E5 . . .',
 'm4':  'B5 . . . A5 . . . D#5 . . . B4 . . .',
 'h1':  'E6 . . B5 . . G5 . . E5 . . B4 . E5 .',
 'h2':  'C6 . . A5 . . E5 . . C5 . . A4 . C5 .',
 'h4':  'A5 . . D#5 . . B4 . . D#5 . . A5 . B5 .',
 'end': 'E5 . . . F4 . . . E4 . . . . . . .'}
def sparse(low, mid, last): return f'{low} . . . hat . {mid} . snare . . . hat . {last} .'
GAS_BASS = {'em': sparse('E3', 'B2', 'E3'), 'f': sparse('F2', 'C3', 'F2'), 'am': sparse('A2', 'E3', 'A2'), 'b': sparse('B2', 'B2', 'D#2')}
GAS_SONG = ('em/em f/f em/em b/b  em/em f/f am/am b/b  m1/em m2/f m3/am m4/b  m1/em m2/f m3/am end/em  '
            'h1/em h2/am h1/em h4/b  h1/em h2/am f/f b/b  m1/em m2/am m3/f m4/b  em/em f/f am/am end/em')
TUNES = [dict(melody=MELODY, bass=BASS, song=SONG), dict(melody=GAS_MELODY, bass=GAS_BASS, song=GAS_SONG)]      # as PLACES in build_art.py

def step(name):
    if name == '.': return 0
    tone, pitch = PITCH[name]; return ('!' in name) << 7 | TONES.index(tone) << 5 | pitch

def write(f, name, data):
    f.write(name + '\n')
    for i in range(0, len(data), 16): f.write('        .byte ' + ','.join(f'${b:02X}' for b in data[i:i + 16]) + '\n')

if __name__ == '__main__':
    os.makedirs(os.path.join(ROOT, 'build'), exist_ok=True)
    with open(os.path.join(ROOT, 'build/sound.inc'), 'w') as f:
        cv, fr, names = [0, 0], [0, 0], []
        for name, notes in SOUNDS.items():
            names.append(f'SND_{name} = {len(cv) - 1}\n')
            for c, v, q, n in notes: cv.append(c << 4 | v); fr.append((n - 1) << 5 | q)
            cv.append(0); fr.append(0)
        write(f, 'NoteCV', cv); write(f, 'NoteF', fr)
        write(f, 'Volume', sum(VOLUME, [])); write(f, 'Tones', TONES)
    with open(os.path.join(ROOT, 'build/tunes.inc'), 'w') as f:      # for each tune 32 bars of bass, then 32 of melody: which of the bars below
        data = []; songs = []
        for n, tune in enumerate(TUNES):
            bars = {}; song = [s.split('/') for s in tune['song'].split()]; assert len(song) == 32
            for part in ('melody', 'bass'):
                for name, text in tune[part].items():
                    steps = [step(w) for w in text.split()]; assert len(steps) == 16, name
                    bars[part, name] = len(data) // 16; data += steps
            songs += [bars['bass', b] for _, b in song] + [bars['melody', m] for m, _ in song]
        write(f, 'SongBars', [(b & 15) << 4 | b >> 4 for b in songs])       # times 16 is the place in Bars, see tunes.asm
        write(f, 'Bars', data)
    open(os.path.join(ROOT, 'build/sounds.inc'), 'w').writelines(names)      # the names, for the other banks
