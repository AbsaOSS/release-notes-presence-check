#
# Copyright 2026 ABSA Group Limited
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#

# Entry points for local development and CI (.github/workflows/test.yml).
# Every Python tool runs through uv, so local runs and CI use the versions pinned in uv.lock.
# CI sets UV_LOCKED=1, so an outdated uv.lock fails the build instead of being updated.

.DEFAULT_GOAL := help

.PHONY: help setup lint format format-check security complexity audit typecheck test coverage links qa

help: ## List available targets
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*## "}; {printf "  %-14s %s\n", $$1, $$2}'

setup: ## Create .venv with the dev dependencies from uv.lock
	uv sync

lint: ## Lint with Ruff (all rules configured in pyproject.toml)
	uv run ruff check .

format: ## Reformat code with Ruff
	uv run ruff format .

format-check: ## Check code formatting with Ruff
	uv run ruff format --check .

security: ## Security checks (Ruff flake8-bandit rules)
	uv run ruff check --select S .

complexity: ## Complexity checks (Ruff mccabe rules)
	uv run ruff check --select C90 .

audit: ## Audit locked dependencies for known vulnerabilities
	uv audit --preview-features audit-command

typecheck: ## Type check with mypy
	uv run mypy .

test: ## Run unit tests
	uv run pytest tests/

coverage: ## Run unit tests with coverage (minimum 80 %)
	uv run pytest --cov=. -v tests/ --cov-fail-under=80

# Not part of qa: it needs lychee on PATH and the network. CI runs it in .github/workflows/link-check.yml.
# This repository's own blob/master links are checked against this checkout, so a new or moved page passes.
# Other Markdown links on github.com are read from raw.githubusercontent.com.
links: ## Check links and anchors in every Markdown page (needs lychee)
	git ls-files -z '*.md' | xargs -0 lychee --no-progress --hidden --include-fragments \
		--max-retries 3 --retry-wait-time 5 --host-concurrency 1 --host-request-interval 1s \
		--remap 'https://github\.com/AbsaOSS/release-notes-presence-check/blob/master/(.*) file://$(CURDIR)/$$1' \
		--remap 'https://github\.com/([^/]+)/([^/]+)/blob/([^/]+)/(.*\.md)(#.*)? https://raw.githubusercontent.com/$$1/$$2/$$3/$$4$$5'

qa: lint format-check security complexity audit typecheck coverage ## Run all quality gates enforced in CI
