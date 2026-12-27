.PHONY: setup test test-changed lint lint-changed lint-fix

# The -changed targets cover only what the branch changes, compared with
# origin/main, or with BASE=<ref>
CHANGED = --changed $(if $(BASE),--base $(BASE))

setup:
	cd test && pnpm install --frozen-lockfile
	python3 -m venv --clear test/.venv
	test/.venv/bin/pip install --require-hashes --only-binary :all: -r test/requirements.txt

test:
	python3 test/scripts/unit-tests.py

test-changed:
	python3 test/scripts/unit-tests.py $(CHANGED)

lint:
	python3 test/scripts/lint.py

lint-changed:
	python3 test/scripts/lint.py $(CHANGED)

lint-fix:
	python3 test/scripts/lint.py --fix
