.PHONY: setup lint lint-fix

setup:
	cd test && pnpm install --frozen-lockfile

lint:
	bash test/scripts/lint.sh

lint-fix:
	bash test/scripts/lint.sh --fix
