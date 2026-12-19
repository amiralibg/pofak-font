PYTHON := .venv/bin/python

.PHONY: all build proof preview clean

all: build proof preview

build:
	$(PYTHON) src/build.py

proof:
	$(PYTHON) src/render_proof.py

preview:
	$(PYTHON) src/build_preview.py

clean:
	rm -rf dist proofs/*.png proofs/*.svg preview/embed.html
