# Keep system-wide PYTHONPATH entries (e.g. ROS) out of the project venv.
unexport PYTHONPATH
# --no-sync: keep what `make setup` installed.
RUN := uv run --no-sync

CONFIG ?= configs/hillstrom.yaml
SEEDS ?= 100
SCENARIOS := $(addprefix configs/observational/,recorded.yaml linear.yaml strong.yaml hidden.yaml)

.PHONY: setup hooks test lint format sample data ab uplift observational memo-numbers figures smoke clean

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

uplift:           ## who responds, and what each targeting plan earns (about 2 minutes)
	$(RUN) promo uplift -c $(CONFIG)

observational:    ## estimators against a known truth, SEEDS campaigns per scenario (about 9 minutes)
	$(RUN) promo observational $(SCENARIOS) --seeds $(SEEDS)

memo-numbers:     ## the numbers in docs/MEMO.md, checked against reports/
	$(RUN) promo memo-numbers

figures:          ## redraw docs/images/ (installs matplotlib)
	uv run --frozen --extra figures promo figures

smoke:            ## all three parts on the committed sample, offline; writes to runs/
	$(RUN) promo ab -c configs/sample.yaml
	$(RUN) promo uplift -c configs/sample.yaml
	$(RUN) promo observational $(SCENARIOS) --seeds 3 --out runs/sample \
		-o dataset.path=data/sample/hillstrom.csv -o dataset.rows=5000

clean:            ## remove run outputs
	rm -rf runs
