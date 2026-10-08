SRC_PATH = app/services/
TEST_PATH = tests/

MAIN	:= embedding.py
MAIN_TEST	:= test_embedding.py

DEV_DEPS		:= flake8 mypy pytest

MYPY_FLAGS	:= --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

run:
	uv run python $(SRC_PATH)$(MAIN) $(ARGS)

# pass argument in the terminal: make run ARGS="whatever"
run-test:
	PYTHONPATH=$(SRC_PATH) uv run python $(TEST_PATH)$(MAIN_TEST)

test:
	uv run pytest -s

lint:
	uv run flake8 $(SRC_PATH)
	uv run mypy $(SRC_PATH) $(MYPY_FLAGS)

lint-strict:
	uv run flake8 $(SRC_PATH)
	uv run mypy $(SRC_PATH) --strict
# Remove temporary files or caches (__pycache__, .mypy__cache)
clean:
	find . -type d \( -name __pycache__ -o -name .mypy_cache -o -name .pytest_cache \) \
	-not -path "./.venv/*" -prune -exec rm -rf {} +


.PHONY: all install check-uv run debug test lint lint-strict clean fclean re
.DELETE_ON_ERROR: