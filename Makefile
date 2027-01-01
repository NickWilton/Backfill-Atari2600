# make        builds build/backfill.bin (16 KB, E7 cartridge) for NTSC consoles, and build/backfill-pal60.bin for PAL ones
# make test   runs every automated test in Stella's core
# make play   opens the game in Stella; make play LEVEL=6 has the title offer that level first; make play PAL=1 shows the PAL version,
#             make play ENDING=1 what happens after the last level, and make play CROSSING=4 the way from one place to the other:
#             there every level is over at the first move
# make solve  finds and records new solutions for every level (minutes); needed after changes to the game's rules or timing
# make critic judges all levels in short; make critic LEVEL="3 4" these two with every check and pictures in build/critic
# make print  draws the box, the cartridge's labels, the manual and the booklet on how the game works for the printer, into print/
ROM := build/backfill.bin
PALROM := build/backfill-pal60.bin
all: $(ROM) $(PALROM)
ifdef PAL
SHOW := $(PALROM)
COLOURS := -Ibuild/pal
TV := -format PAL60
else
SHOW := $(ROM)
endif
build/unpack.inc: tools/build_levels.py tools/routes.py $(wildcard levels/*.txt)
	@mkdir -p build
	python3 tools/build_levels.py
build/art.inc: tools/build_art.py
	@mkdir -p build
	python3 tools/build_art.py
build/pal/art.inc: tools/build_art.py
	python3 tools/build_art.py pal
build/sound.inc: tools/build_sound.py      # and tunes.inc
	@mkdir -p build
	python3 tools/build_sound.py
$(ROM): $(wildcard src/*.asm) build/unpack.inc build/art.inc build/sound.inc
	dasm src/backfill.asm -Isrc -Ibuild -f3 -o$@ -sbuild/backfill.sym -lbuild/backfill.lst
$(PALROM): $(ROM) build/pal/art.inc
	dasm src/backfill.asm -Ibuild/pal -Isrc -Ibuild -f3 -o$@ -sbuild/backfill-pal60.sym
build/harness/libbf.dylib: tools/harness/bridge.cxx tools/harness/Makefile
	$(MAKE) -C tools/harness -j8
test: $(ROM) $(PALROM) build/harness/libbf.dylib
	python3 tests/run.py
play: $(SHOW)
ifneq ($(LEVEL)$(ENDING)$(CROSSING),)
	@dasm src/backfill.asm $(COLOURS) -Isrc -Ibuild -f3 $(if $(ENDING),-DENDING=1,-DFIRSTLEVEL=$(or $(CROSSING),$(LEVEL)) $(if $(CROSSING),-DCROSSING=1)) -obuild/from-level.bin > /dev/null
	tools/vendor/stella-7.0/stella -bs E7 $(TV) build/from-level.bin
else
	tools/vendor/stella-7.0/stella -bs E7 $(TV) $(SHOW)
endif
solve: $(ROM) build/harness/libbf.dylib
	python3 tools/solve.py $$(ls levels | sed -n 's/^0*\([0-9]*\)\.txt$$/\1/p')
critic: $(ROM) build/harness/libbf.dylib
	python3 tools/critic.py $(LEVEL)
print: $(ROM) build/harness/libbf.dylib
	python3 tools/print/export.py
.PHONY: all test play solve critic print
