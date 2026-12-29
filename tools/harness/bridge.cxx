// Small C interface over Stella's own emulation core, for the automated tests.
// Everything runs without a window. See core.py for the Python side.
#include <cstring>
#include <fstream>
#include <vector>
// Standard and shared headers first, so the access override below touches only Stella's two classes
#include "bspf.hxx"
#include <ranges>
#include <chrono>
#include <functional>
#include <map>
#include <mutex>
#include <set>
#include <thread>
#include "OSystemLIBRETRO.hxx"
#include "Cart.hxx"

#define private public
#define protected public
#include "StellaLIBRETRO.hxx"
#include "CartE7.hxx"
#include "M6502.hxx"
#undef private
#undef protected
#include "TIA.hxx"
#include "M6532.hxx"
#include "Event.hxx"

struct Poke { int32_t addr, value, line, clock; };
static std::vector<Poke> pokes;
static bool logging = false;
static StellaLIBRETRO* st = nullptr;

// Called from the hooked TIA::poke: every write to the video chip, with its scanline and colour clock
void bf_tia_poke(unsigned addr, unsigned value, unsigned line, unsigned clock) {
  if (logging) pokes.push_back({int32_t(addr), int32_t(value), int32_t(line), int32_t(clock)});
}

// Stella's libretro file layer asks the front end for the ROM through this
uInt32 libretro_read_rom(void* data) {
  memcpy(data, st->getROM(), st->getROMSize());
  return st->getROMSize();
}

static TIA& tia() { return st->osystem().console().tia(); }

extern "C" {

int bf_load(const char* path) {
  std::ifstream f(path, std::ios::binary);
  std::vector<char> rom((std::istreambuf_iterator<char>(f)), {});
  if (rom.empty()) return 0;
  delete st;
  st = new StellaLIBRETRO();
  st->setROM(path, rom.data(), rom.size());
  return st->create(false) ? 1 : 0;
}

// One frame, from one VSYNC to the next. Returns the number of scanlines it took.
int bf_frame() {
  st->updateInput();
  int guard = 0; // a ROM that crashed or stopped sending VSYNC must fail the test, not hang it
  do { tia().updateScanline(); if (++guard > 2000) return -1; } while (tia().scanlines() != 0);
  if (tia().newFramePending()) tia().renderToFrameBuffer();
  return int(tia().scanlinesLastFrame());
}

const char* bf_cart() {
  static std::string s; s = st->osystem().console().cartridge().name(); return s.c_str();
}

void bf_joy(int up, int down, int left, int right, int fire) {
  st->setInputEvent(Event::LeftJoystickUp, up);
  st->setInputEvent(Event::LeftJoystickDown, down);
  st->setInputEvent(Event::LeftJoystickLeft, left);
  st->setInputEvent(Event::LeftJoystickRight, right);
  st->setInputEvent(Event::LeftJoystickFire, fire);
}
void bf_switches(int select, int reset) {
  st->setInputEvent(Event::ConsoleSelect, select);
  st->setInputEvent(Event::ConsoleReset, reset);
}

int bf_pc() { return st->osystem().console().system().m6502().PC; }
void bf_step() { tia().updateScanlineByStep(); }
void bf_input() { st->updateInput(); }              // bf_frame does this itself; bf_step doesn't
// CPU cycles since VSYNC
int bf_cycle() { return int(tia().scanlines()) * 76 + int(tia().clocksThisLine()) / 3; }

uint8_t* bf_ram() { return const_cast<uint8_t*>(st->osystem().console().system().m6532().getRAM()); }
uint8_t* bf_cartram() { return static_cast<CartridgeE7&>(st->osystem().console().cartridge()).myRAM.data(); }

// Picture as raw TIA colour values, 160 wide
const uint8_t* bf_screen() { return tia().frameBuffer(); }
int bf_height() { return int(tia().height()); }
int bf_startline() { return int(tia().startLine()); }

void bf_log(int on) { logging = on; pokes.clear(); }
int bf_pokes(const Poke** out) { *out = pokes.data(); return int(pokes.size()); }

}
