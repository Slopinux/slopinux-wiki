SLOPWIKI ?= ../slopwiki/slopwiki.py
SEARCH ?= --search full

.PHONY: all check

all:
	python3 "$(SLOPWIKI)" --theme theme $(SEARCH)

check:
	python3 "$(SLOPWIKI)" --theme theme $(SEARCH) --check
	python3 -B tests/check_site.py "$(SLOPWIKI)"
	python3 -B tests/examples.py
