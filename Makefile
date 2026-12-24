.PHONY: setup test lint changed fix

# `make lint changed` or `make test changed` covers only what the branch changes,
# compared with origin/main, or with BASE=<ref>. `make lint fix` fixes formatting
OPTIONS = $(if $(filter changed,$(MAKECMDGOALS)),--changed) \
	$(if $(BASE),--base $(BASE))

setup:
	cd test && pnpm install --frozen-lockfile

test:
	python3 test/scripts/unit-tests.py $(OPTIONS)

lint:
	python3 test/scripts/lint.py $(if $(filter fix,$(MAKECMDGOALS)),--fix) $(OPTIONS)

# Only words for the targets above to see
changed fix:
	@:
