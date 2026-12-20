PYTHON := .venv/bin/python

.PHONY: all build posters proof preview clean

all: build posters preview

build:
	$(PYTHON) src/build.py

posters:
	$(PYTHON) src/render_posters.py

proof:
	$(PYTHON) src/render_proof.py

preview:
	$(PYTHON) src/build_preview.py

clean:
	rm -rf dist proofs/*.png proofs/*.svg preview/embed.html

.PHONY: test
test:
	$(PYTHON) -m unittest discover -s tests
