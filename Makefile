.PHONY: setup test lint lint-fix changed

# `make lint changed` or `make test changed` covers only what the branch changes,
# compared with origin/main, or with BASE=<ref>
OPTIONS = $(if $(filter changed,$(MAKECMDGOALS)),--changed) \
	$(if $(BASE),--base $(BASE))

setup:
	cd test && pnpm install --frozen-lockfile

test:
	python3 test/scripts/unit-tests.py $(OPTIONS)

lint:
	python3 test/scripts/lint.py $(OPTIONS)

lint-fix:
	python3 test/scripts/lint.py --fix $(OPTIONS)

# Only a word for the targets above to see
changed:
	@:
