SLOPWIKI ?= ../slopwiki/slopwiki.py

.PHONY: all check

all:
	python3 "$(SLOPWIKI)" --theme theme

check:
	python3 "$(SLOPWIKI)" --theme theme --check
	python3 -B tests/check_site.py "$(SLOPWIKI)"
