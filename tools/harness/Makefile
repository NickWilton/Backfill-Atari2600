# Builds build/harness/libbf.dylib: Stella's core, two logging hooks, and bridge.cxx.
ROOT := $(abspath $(dir $(lastword $(MAKEFILE_LIST)))/../..)
CORE_DIR := $(ROOT)/tools/vendor/stella-7.0/src
OUT := $(ROOT)/build/harness
include $(CORE_DIR)/os/libretro/Makefile.common
SRC := $(filter-out %/libretro.cxx %/tia/TIA.cxx %/CartE7.cxx,$(SOURCES_CXX))
OBJ := $(patsubst $(CORE_DIR)/%.cxx,$(OUT)/%.o,$(SRC)) $(OUT)/TIA_hooked.o $(OUT)/CartE7_hooked.o $(OUT)/bridge.o
CXXFLAGS := -std=c++20 -O2 -fPIC -w -D__LIB_RETRO__ -DSOUND_SUPPORT $(INCFLAGS)

.DEFAULT_GOAL := $(OUT)/libbf.dylib
$(OUT)/libbf.dylib: $(OBJ)
	$(CXX) -dynamiclib -o $@ $^
$(OUT)/%.o: $(CORE_DIR)/%.cxx
	@mkdir -p $(@D)
	$(CXX) $(CXXFLAGS) -c $< -o $@
# Changes to Stella: report each write to the video chip
$(OUT)/TIA_hooked.cxx: $(CORE_DIR)/emucore/tia/TIA.cxx
	@mkdir -p $(@D)
	awk '/^bool TIA::poke\(uInt16 address, uInt8 value\)/{p=1} {print} p&&/updateEmulation\(\);/{print "  bf_tia_poke(address & 0x3F, value, scanlines(), clocksThisLine());"; p=0; n++} END{exit n!=1}' $< > $@.body
	(echo 'void bf_tia_poke(unsigned, unsigned, unsigned, unsigned);'; cat $@.body) > $@ && rm $@.body
$(OUT)/TIA_hooked.o: $(OUT)/TIA_hooked.cxx
	$(CXX) $(CXXFLAGS) -c $< -o $@
# ... and each use of the cartridge RAM through the wrong address
$(OUT)/CartE7_hooked.cxx: $(CORE_DIR)/emucore/CartE7.cxx
	@mkdir -p $(@D)
	(echo 'void bf_port(int, unsigned);'; awk '/return peekRAM\(/{print "    bf_port(0, peekAddress);"; n++} /pokeRAM\(myRAM/{print "      bf_port(1, pokeAddress);"; n++} /pokeRAM\(dummy/{print "      bf_port(2, pokeAddress);"; n++} {print} END{exit n!=6}' $<) > $@.new && mv $@.new $@
$(OUT)/CartE7_hooked.o: $(OUT)/CartE7_hooked.cxx
	$(CXX) $(CXXFLAGS) -c $< -o $@
$(OUT)/bridge.o: bridge.cxx
	@mkdir -p $(@D)
	$(CXX) $(CXXFLAGS) -c $< -o $@
