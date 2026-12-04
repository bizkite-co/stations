#!/usr/bin/env bash
PHONY: help
help: ## Display this help screen
    @echo "Available commands:"
    @awk 'BEGIN {FS = ":.*?## "}; /^[a-zA-Z0-9_-]+:.*?## / {printf "  \033[32m%-20s\033[0m %s\n", $$1, $$2}' $(MAKEFILE_LIST)

# ==============================================================================
# Application Tasks
# ==============================================================================

setup: ## Setup the project
	uv sync --project python

version: ## Run verkit version command
	uv run --project python stations version

inspect:
	uv run --project python stations inspect $(ARGS)

release:
	@test -n "$(PART)" || (echo 'Set PART=major, minor, or patch' >&2; exit 2)
	uv run --project python stations version release $(PART) $(if $(filter 1 true yes,$(NO_PUSH)),--no-push,)
