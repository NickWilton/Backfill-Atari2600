# make        builds build/backfill.a26 (16 KB, E7 cartridge)
# make test   runs every automated test in Stella's core
# make play   opens the game in Stella
ROM := build/backfill.a26
all: $(ROM)
build/levels.inc: tools/build_levels.py $(wildcard levels/*.txt)
	@mkdir -p build
	python3 tools/build_levels.py
build/tables.inc: build/art.inc
build/art.inc: tools/build_art.py
	@mkdir -p build
	python3 tools/build_art.py
$(ROM): $(wildcard src/*.asm) build/levels.inc build/art.inc build/tables.inc
	dasm src/backfill.asm -Isrc -Ibuild -f3 -o$@ -sbuild/backfill.sym -lbuild/backfill.lst
build/harness/libbf.dylib: tools/harness/bridge.cxx tools/harness/Makefile
	$(MAKE) -C tools/harness -j8
test: $(ROM) build/harness/libbf.dylib
	python3 tests/run.py
play: $(ROM)
	tools/vendor/stella-7.0/stella -bs E7 $(ROM)
.PHONY: all test play
