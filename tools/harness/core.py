"""Drives Stella's emulation core without a window. Used by the tests and tools."""
import ctypes as C, os, struct, zlib

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
W = 160
# TIA write registers the tests care about
WSYNC, NUSIZ1, COLUP0, COLUP1, COLUPF, CTRLPF = 0x02, 0x05, 0x06, 0x07, 0x08, 0x0A
PF0, PF1, PF2, RESP0, RESP1, GRP0, GRP1, HMOVE = 0x0D, 0x0E, 0x0F, 0x10, 0x11, 0x1B, 0x1C, 0x2A


class Poke(C.Structure):
    _fields_ = [(n, C.c_int32) for n in ('addr', 'value', 'line', 'clock')]


class Core:
    mute = False          # right difficulty switch: no music
    def __init__(self, rom=None, key=None):
        """key: the 32 KB of a SaveKey in the right port. Without them there is nothing in it."""
        self.lib = L = C.CDLL(os.path.join(ROOT, 'build/harness/libbf.dylib'))
        for f in ('bf_ram', 'bf_cartram', 'bf_screen', 'bf_eeprom'):
            getattr(L, f).restype = C.POINTER(C.c_uint8)
        L.bf_cart.restype = C.c_char_p
        rom = rom or os.environ.get('BF_ROM') or os.path.join(ROOT, 'build/backfill.bin')
        if not L.bf_load(rom.encode()):
            raise RuntimeError('Stella could not start ' + rom)
        if key is not None: assert len(key) == 32768; L.bf_key(bytes(key))
        self.symbols = self._symbols(os.path.splitext(rom)[0] + '.sym')

    @staticmethod
    def _symbols(path):
        out = {}
        if os.path.exists(path):
            for line in open(path):
                p = line.split()
                if len(p) >= 2:
                    try: out[p[0]] = int(p[1], 16)
                    except ValueError: pass
        return out

    cart = property(lambda s: s.lib.bf_cart().decode())

    def frame(self, n=1):
        """Run n frames and return the scanline count of the last one."""
        for _ in range(n): lines = self.lib.bf_frame()
        return lines

    def to_title(self):
        """From power-on past the credits to the title, on show for a moment. As if there were no credits: frame counter and theme start there."""
        y = self.symbols
        if 'CREDITS' not in y: self.frame(10); return
        self.frame(8)                                        # their words are put together by now
        for n in range(y['OLDLOOK'], y['TEXT']): self.lib.bf_cartram()[1792 + (n & 255)] = 0
        for n in range(y['LEVEL'], y['PLACE'] + 1):
            if n != y['TEMPO'] and n != y['START']: self.lib.bf_cartram()[1792 + (n & 255)] = 0
        self.poke('frame', 255); self.poke('tTime', 1); self.frame(9)

    def watch(self):
        """From now on, note in every frame when the game's work above and below the picture is done."""
        self.lib.bf_watch(self.symbols['waitTop'], self.symbols['bottom'])

    def done_at(self):
        """Those two times in the last frame, in CPU cycles since VSYNC."""
        return self.lib.bf_arrived(0), self.lib.bf_arrived(1)

    def joy(self, keys=''):
        self.lib.bf_joy(*(int(k in keys) for k in 'UDLRF'))

    def switches(self, select=False, reset=False, pause=False, hard=False):
        """The console's switches. Pause is the colour switch, hard the left difficulty switch.
        The right one follows self.mute."""
        self.lib.bf_switches(int(select), int(reset), int(pause), int(hard), int(self.mute))

    def save(self):
        """The whole machine, to go back to later."""
        n = self.lib.bf_state_size(); b = C.create_string_buffer(n); self.lib.bf_save(b, n); return b.raw

    def restore(self, state): self.lib.bf_restore(state, len(state))

    def peek(self, name, i=0):
        return self.lib.bf_ram()[self.symbols[name] + i - 0x80]

    def poke(self, name, value, i=0):
        self.lib.bf_ram()[self.symbols[name] + i - 0x80] = value & 255

    def peek3(self, name, i=0):
        """A variable in page 3 of the cartridge's 256-byte RAM."""
        return self.lib.bf_cartram()[1792 + (self.symbols[name] & 255) + i]

    def poke3(self, name, value, i=0):
        self.lib.bf_cartram()[1792 + (self.symbols[name] & 255) + i] = value & 255

    def cartram(self):
        return C.string_at(self.lib.bf_cartram(), 2048)

    def key(self):
        """What is on the SaveKey now."""
        return C.string_at(self.lib.bf_eeprom(), 32768)

    def pokes(self):
        """Run one frame, returning every write to the video chip as (addr, value, line, clock)."""
        self.lib.bf_log(1); self.frame()
        p = C.POINTER(Poke)(); n = self.lib.bf_pokes(C.byref(p))
        out = [(q.addr, q.value, q.line, q.clock) for q in p[:n]]
        self.lib.bf_log(0)
        return out

    def screen(self):
        """The picture as rows of 160 TIA colour values."""
        h = self.lib.bf_height(); b = C.string_at(self.lib.bf_screen(), W * h)
        return [b[y * W:(y + 1) * W] for y in range(h)]


# Hue row then brightness, matching the approved mockup
_PAL = '''000000 4a4a4a 6f6f6f 8e8e8e aaaaaa c0c0c0 d6d6d6 ececec 484800 69690f 86861d a2a22a bbbb35 d2d240 e8e84a fcfc54
7c2c00 904811 a26221 b47a30 c3903d d2a44a dfb755 ecc860 901c00 a33915 b55328 c66c3a d5824a e39759 f0aa67 fcbc74
940000 a71a1a b83232 c84848 d65c5c e46f6f f08080 fc9090 840064 97197a a8308f b846a2 c659b3 d46cc3 e07cd2 ec8ce0
500084 68199a 7d30ad 9246c0 a459d0 b56ce0 c57cee d48cfc 140090 331aa3 4e32b5 6848c6 7f5cd5 956fe3 a980f0 bc90fc
000094 181aa7 2d32b8 4248c8 545cd6 656fe4 7580f0 8490fc 001c88 183b9d 2d57b0 4272c2 548ad2 65a0e1 75b5ef 84c8fc
003064 185080 2d6d98 4288b0 54a0c5 65b7d9 75cceb 84e0fc 004030 18624e 2d8169 429e82 54b899 65d1ae 75e7c2 84fcd4
004400 1a661a 328432 48a048 5cba5c 6fd26f 80e880 90fc90 143c00 355f18 527e2d 6e9c42 87b754 9ed065 b4e775 c8fc84
303800 505916 6d762b 88923e a0ab4f b7c25f ccd86e e0ec7c 482c00 694d14 866a26 a28638 bb9f47 d2b656 e8cc63 fce070'''.split()
RGB = [bytes.fromhex(c) for c in _PAL]


def png(rows, path, sx=6, sy=3):
    """Save a picture, with the wide pixels a TV would show."""
    raw = b''.join((b'\0' + b''.join(RGB[(c >> 1) & 127] * sx for c in r)) * sy for r in rows)
    chunk = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    head = struct.pack('>IIBBBBB', W * sx, len(rows) * sy, 8, 2, 0, 0, 0)
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', head) + chunk(b'IDAT', zlib.compress(raw)) + chunk(b'IEND', b''))
