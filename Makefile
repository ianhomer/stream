.PHONY: setup test lint lint-fix

setup:
	cd test && pnpm install --frozen-lockfile

test:
	PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s packages -t packages

lint:
	python3 test/scripts/lint.py

lint-fix:
	python3 test/scripts/lint.py --fix
