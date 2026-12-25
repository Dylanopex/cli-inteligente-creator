NAME ?= meu-cli

.PHONY: install-local uninstall test lint smoke

install-local:
	uv tool install --editable . --force

uninstall:
	uv tool uninstall $(NAME)

test:
	uv run pytest -q

lint:
	uv run ruff check .

smoke:
	cd /tmp && command -v $(NAME) && $(NAME) --help >/dev/null && $(NAME) doctor --json
