# Keep system-wide PYTHONPATH entries (e.g. ROS) out of the project venv.
unexport PYTHONPATH
# --no-sync: keep what `make setup` installed.
RUN := uv run --no-sync

CONFIG ?= configs/hillstrom.yaml

.PHONY: setup hooks test lint format sample data ab uplift clean

setup:            ## core + dev tools; enough for tests
	uv sync --frozen

hooks:
	$(RUN) pre-commit install

test:
	$(RUN) pytest

lint:
	$(RUN) ruff check src tests
	$(RUN) ruff format --check src tests

format:
	$(RUN) ruff check --fix src tests
	$(RUN) ruff format src tests

sample:           ## rebuild the committed synthetic sample
	$(RUN) promo sample

data:             ## download the real experiment (4 MB), checked against its hash
	$(RUN) promo data

ab:               ## what each email changed; writes to reports/
	$(RUN) promo ab -c $(CONFIG)

uplift:           ## who responds, and what each targeting plan earns (2 to 4 minutes)
	$(RUN) promo uplift -c $(CONFIG)

clean:            ## remove run outputs
	rm -rf runs
