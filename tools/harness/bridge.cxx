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
#include "Console.hxx"
#include "SaveKey.hxx"
#include "MT24LC256.hxx"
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

// Called from the hooked CartridgeE7. The cartridge RAM has separate addresses for reading and writing, and using the
// wrong one spoils data on a real cartridge. An indexed store reads its address just before it writes there: harmless.
static int wrongPort = 0, readAt = -1;
void bf_port(int kind, unsigned addr) {              // 0 a read where only writes belong, 1 a proper write, 2 a write where only reads belong
  if (readAt >= 0 && !(kind == 1 && int(addr) == readAt)) ++wrongPort;
  readAt = kind == 0 ? int(addr) : -1;
  if (kind == 2) ++wrongPort;
}

// Stella's libretro file layer asks the front end for the ROM through this
uInt32 libretro_read_rom(void* data) {
  memcpy(data, st->getROM(), st->getROMSize());
  return st->getROMSize();
}

static TIA& tia() { return st->osystem().console().tia(); }

// Stella clears every held button once, half a second after it starts, so the stick and switches are
// set again before each frame.
static int stick[5], other[4], panel[5];          // panel: Select, Reset, black and white, difficulty A left and right
static void hold() {
  const Event::Type e[5] = {Event::LeftJoystickUp, Event::LeftJoystickDown, Event::LeftJoystickLeft,
                            Event::LeftJoystickRight, Event::LeftJoystickFire};
  for (int i = 0; i < 5; ++i) st->setInputEvent(e[i], stick[i]);
  const Event::Type r[4] = {Event::RightJoystickUp, Event::RightJoystickDown, Event::RightJoystickLeft, Event::RightJoystickRight};
  for (int i = 0; i < 4; ++i) st->setInputEvent(r[i], other[i]);
  st->setInputEvent(Event::ConsoleSelect, panel[0]); st->setInputEvent(Event::ConsoleReset, panel[1]);
  st->setInputEvent(Event::ConsoleBlackWhite, panel[2]); st->setInputEvent(Event::ConsoleColor, !panel[2]);
  st->setInputEvent(Event::ConsoleLeftDiffA, panel[3]); st->setInputEvent(Event::ConsoleLeftDiffB, !panel[3]);
  st->setInputEvent(Event::ConsoleRightDiffA, panel[4]); st->setInputEvent(Event::ConsoleRightDiffB, !panel[4]);
}

static int watched[2] = {-1, -1}, arrived[2];     // see bf_watch

// The memory of the SaveKey in the right port, if there is one
static MT24LC256* key() {
  auto* k = dynamic_cast<SaveKey*>(st->osystem().console().myRightControl.get());
  return k ? k->myEEPROM.get() : nullptr;
}
static void unplug() { if (st && key()) key()->myDataChanged = false; }      // or Stella would write a file

extern "C" {

// Puts a SaveKey with these 32 KB in the right port, or a joystick for no data. Stella chooses one by itself: see bf_detected
static int detected;
void bf_key(const uint8_t* data) {
  Console& c = st->osystem().console();
  if (!data) detected = key() != nullptr;
  unplug();
  c.myRightControl = c.getControllerPort(data ? Controller::Type::SaveKey : Controller::Type::Joystick, Controller::Jack::Right, "");
  if (data) memcpy(key()->myData.get(), data, MT24LC256::FLASH_SIZE);
}
int bf_detected() { return detected; }
uint8_t* bf_eeprom() { return key() ? key()->myData.get() : nullptr; }

int bf_load(const char* path) {
  std::ifstream f(path, std::ios::binary);
  std::vector<char> rom((std::istreambuf_iterator<char>(f)), {});
  if (rom.empty()) return 0;
  unplug(); delete st; memset(stick, 0, sizeof stick); memset(other, 0, sizeof other); memset(panel, 0, sizeof panel); watched[0] = -1;
  st = new StellaLIBRETRO();
  st->setROM(path, rom.data(), rom.size());
  const bool ok = st->create(false); if (ok) bf_key(nullptr);
  wrongPort = 0; readAt = -1;
  return ok ? 1 : 0;
}

int bf_pc() { return st->osystem().console().system().m6502().PC; }
// CPU cycles since VSYNC
int bf_cycle() { return int(tia().scanlines()) * 76 + int(tia().clocksThisLine()) / 3; }

// From now on bf_frame notes when the program first gets to each of these two addresses.
void bf_watch(int a, int b) { watched[0] = a & 0x1FFF; watched[1] = b & 0x1FFF; }
int bf_arrived(int i) { return arrived[i]; }

// One frame, from one VSYNC to the next. Returns the number of scanlines it took.
int bf_frame() {
  hold(); st->updateInput();
  int guard = 0; // a ROM that crashed or stopped sending VSYNC must fail the test, not hang it
  if (watched[0] < 0)
    do { tia().updateScanline(); if (++guard > 2000) return -1; } while (tia().scanlines() != 0);
  else {
    arrived[0] = arrived[1] = -1;
    for (int line = 0, last = 0; ; last = line) {
      tia().updateScanlineByStep(); if (++guard > 200000) return -1;
      line = int(tia().scanlines()); if (line < last) break;
      for (int i = 0; i < 2; ++i)
        if (arrived[i] < 0 && (bf_pc() & 0x1FFF) == watched[i]) arrived[i] = bf_cycle();
    }
  }
  if (tia().newFramePending()) tia().renderToFrameBuffer();
  return int(tia().scanlinesLastFrame());
}

const char* bf_cart() {
  static std::string s; s = st->osystem().console().cartridge().name(); return s.c_str();
}

void bf_joy(int up, int down, int left, int right, int fire) {
  const int now[5] = {up, down, left, right, fire};
  memcpy(stick, now, sizeof stick);
  hold();
}
void bf_right(int up, int down, int left, int right) {      // the other joystick
  const int now[4] = {up, down, left, right};
  memcpy(other, now, sizeof other);
  hold();
}
void bf_switches(int select, int reset, int blackWhite, int hard, int rightHard) {
  const int now[5] = {select, reset, blackWhite, hard, rightHard};
  memcpy(panel, now, sizeof panel);
  hold();
}

int bf_wrong_port() { return wrongPort + (readAt >= 0); }
int bf_peek(int addr) { return st->osystem().console().system().peek(uint16_t(addr)); }
void bf_poke(int addr, int value) { st->osystem().console().system().poke(uint16_t(addr), uint8_t(value)); }

int bf_sp() { return st->osystem().console().system().m6502().SP; }
void bf_step() { tia().updateScanlineByStep(); }
void bf_input() { hold(); st->updateInput(); }              // bf_frame does this itself; bf_step doesn't

uint8_t* bf_ram() { return const_cast<uint8_t*>(st->osystem().console().system().m6532().getRAM()); }
uint8_t* bf_cartram() { return static_cast<CartridgeE7&>(st->osystem().console().cartridge()).myRAM.data(); }

// Picture as raw TIA colour values, 160 wide
const uint8_t* bf_screen() { return tia().frameBuffer(); }
int bf_height() { return int(tia().height()); }
int bf_startline() { return int(tia().startLine()); }

// Whole machine states, for the level solver
int bf_state_size() { return int(st->getStateSize()); }
int bf_save(void* to, int size) { return st->saveState(to, size); }
int bf_restore(const void* from, int size) { return st->loadState(from, size); }

void bf_log(int on) { logging = on; pokes.clear(); }
int bf_pokes(const Poke** out) { *out = pokes.data(); return int(pokes.size()); }

}
