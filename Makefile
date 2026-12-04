.DEFAULT_GOAL := help

.PHONY: help setup version inspect release

help:
	@printf '%s\n' \
	  'Stations development commands:' \
	  '  make setup                         Sync the Python project environment' \
	  '  make version                       Show the package version' \
	  '  make inspect [ARGS="..."]          Run stations inspect' \
	  '  make release PART=patch [NO_PUSH=1]'

setup:
	uv sync --project python

version:
	uv run --project python stations version

inspect:
	uv run --project python stations inspect $(ARGS)

release:
	@test -n "$(PART)" || (echo 'Set PART=major, minor, or patch' >&2; exit 2)
	uv run --project python stations version release $(PART) $(if $(filter 1 true yes,$(NO_PUSH)),--no-push,)
