PREFIX ?= /usr/local
BINDIR := $(PREFIX)/bin
LIBDIR := $(PREFIX)/lib/asciisamurai

.PHONY: install uninstall run

run:
	@python3 ./asciisamurai

install:
	install -d "$(DESTDIR)$(BINDIR)"
	install -d "$(DESTDIR)$(LIBDIR)/asciisamurai"
	install -m 644 src/asciisamurai/*.py "$(DESTDIR)$(LIBDIR)/asciisamurai/"
	printf '#!/usr/bin/env python3\nimport sys\nsys.path.insert(0, "%s")\nfrom asciisamurai.cli import main\nsys.exit(main())\n' "$(LIBDIR)" > "$(DESTDIR)$(BINDIR)/asciisamurai"
	chmod 755 "$(DESTDIR)$(BINDIR)/asciisamurai"
	@echo "Installed asciisamurai to $(DESTDIR)$(BINDIR)/asciisamurai"

uninstall:
	rm -f "$(DESTDIR)$(BINDIR)/asciisamurai"
	rm -rf "$(DESTDIR)$(LIBDIR)"
	@echo "Uninstalled asciisamurai from $(PREFIX)"
