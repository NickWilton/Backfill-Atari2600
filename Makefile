# make        builds build/backfill.a26 (16 KB, E7 cartridge)
# make test   runs every automated test in Stella's core
# make play   opens the game in Stella; make play LEVEL=6 has the title offer that level first
# make solve  finds and records new solutions for every level (minutes); needed after changes to the game's rules or timing
ROM := build/backfill.a26
all: $(ROM)
build/levels1.inc: tools/build_levels.py tools/routes.py $(wildcard levels/*.txt)
	@mkdir -p build
	python3 tools/build_levels.py
build/art.inc: tools/build_art.py
	@mkdir -p build
	python3 tools/build_art.py
build/sound.inc: tools/build_sound.py
	@mkdir -p build
	python3 tools/build_sound.py
$(ROM): $(wildcard src/*.asm) build/levels1.inc build/art.inc build/sound.inc
	dasm src/backfill.asm -Isrc -Ibuild -f3 -o$@ -sbuild/backfill.sym -lbuild/backfill.lst
build/harness/libbf.dylib: tools/harness/bridge.cxx tools/harness/Makefile
	$(MAKE) -C tools/harness -j8
test: $(ROM) build/harness/libbf.dylib
	python3 tests/run.py
play: $(ROM)
ifdef LEVEL
	@dasm src/backfill.asm -Isrc -Ibuild -f3 -DFIRSTLEVEL=$(LEVEL) -obuild/from-level.a26 > /dev/null
	tools/vendor/stella-7.0/stella -bs E7 build/from-level.a26
else
	tools/vendor/stella-7.0/stella -bs E7 $(ROM)
endif
solve: $(ROM) build/harness/libbf.dylib
	python3 tools/solve.py $$(seq 1 24)
.PHONY: all test play solve
