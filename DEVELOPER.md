# Release Notes Presence Check: developer guide

## Purpose

This page is how to change this repository: setup, the quality gates, a local run, how the action runs, what CI
runs, and how a release is versioned and cut.

Read before: [README](README.md) · Next: [Contributing](CONTRIBUTING.md)

## Contents

- [Setup](#setup)
- [Gates](#gates)
- [Run locally](#run-locally)
- [Action runtime](#action-runtime)
- [CI](#ci)
- [Versioning](#versioning)
- [Release](#release)

## Setup

1. Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and GNU Make; on Windows, use Git Bash or
   WSL.
2. Run `make setup`: uv creates `.venv` with the development dependencies pinned in `uv.lock`.
3. Run a tool in it with `uv run`, for example `uv run pytest tests/utils/test_logging_config.py`.

- The supported floor is Python 3.11, as `pyproject.toml` `requires-python` states; uv uses an installed interpreter
  or downloads one.
- Development tools are in `[dependency-groups].dev`; the action has no runtime dependency
  ([Action runtime](#action-runtime)). After a change, run `uv lock` and commit `pyproject.toml` with `uv.lock`.
- Dependabot keeps both files up to date.

## Gates

`make qa` runs every gate. Run it before opening a pull request; CI runs `make -k qa`, the same targets in one
step.

| Target | Runs | Gate |
|---|---|---|
| `make lint` | Ruff, rules in `[tool.ruff.lint]` | clean |
| `make format-check` | Ruff format in check mode; `make format` rewrites the files | clean |
| `make security` | Ruff `S` rules (flake8-bandit) | clean |
| `make complexity` | Ruff `C90` rules (mccabe) | complexity at most 10 |
| `make audit` | `uv audit` against the OSV database | no known vulnerability |
| `make typecheck` | mypy | clean |
| `make test` | pytest over `tests/` | pass |
| `make coverage` | pytest with coverage | at least 80 % |

- `make links` checks links and anchors in every Markdown page; it needs [lychee](https://lychee.cli.rs/) and the network.
- `make help` lists every target; `make -k qa` reports every failing gate in one run.
- `uv run ruff check --fix .` fixes many lint findings.
- `uv audit` is a preview feature of uv; the `audit` target opts in with `--preview-features audit-command`.

## Run locally

Run the action's script against a real pull request, with a token that can read it:

```shell
export INPUT_GITHUB_TOKEN="$GITHUB_TOKEN"
export INPUT_PR_NUMBER=35
export INPUT_GITHUB_REPOSITORY="AbsaOSS/release-notes-presence-check"
export INPUT_LOCATION="body"
export INPUT_TITLE="## [Rr]elease [Nn]otes"
export INPUT_SKIP_LABELS="no RN"
export INPUT_SKIP_PLACEHOLDERS="TBD"
uv run python main.py
```

- Each input reaches `main.py` as `INPUT_<NAME>`, upper case with `_` for `-`, as `action.yml` maps it.
- `run_me.sh` in the repository root is ignored by git: keep a script like the one above there.

## Action runtime

`action.yml` runs `main.py` on the caller's Python and installs nothing. What the caller provides:
[Prerequisites](docs/action.md#prerequisites).

- A first step checks that `python` on `PATH` is 3.11 or later, and fails otherwise.
- `main.py` then runs on that interpreter: no venv, no download, and the caller's `PATH` stays as it was.
- `[project].dependencies` in `pyproject.toml` stays empty; the code uses the standard library only.
  - Why: a runtime dependency would have to be installed in every workflow that calls the action.
- `Action Smoke Test` runs the action through `uses: ./`, the way a caller does.

## CI

| Workflow | Runs on | Does |
|---|---|---|
| `test.yml` | every pull request | `Quality Gates`: `make -k qa` on Python 3.11; `Action Smoke Test`: the action through `uses: ./` |
| `check_pr_release_notes.yml` | pull requests to `master` | `check-release-notes`: release notes present and the first bullet not the `TBD` placeholder |
| `link-check.yml` | pushes to `master`, pull requests, manual | `make links` |
| `release_draft.yml` | manual | the release notes, the tag and a draft release ([Release](#release)) |
| `dependabot.yml` | Dependabot's pull requests | approval and auto-merge |

- The `master` ruleset requires `Quality Gates`, `Action Smoke Test` and `check-release-notes`.
- Every `uses:` of another repository is pinned to a full commit SHA.

## Versioning

- Releases follow Semantic Versioning: `vMAJOR.MINOR.PATCH`; the latest is `v0.4.0`.
- Callers pin a release tag, such as `@v0.4.0`, or its commit SHA.
- While the version is `0.x`, a minor release may break and a patch never does; the release notes name each breaking
  change with its migration.
- The inputs, their defaults and the pass rules are the contract: changing one is a breaking change.
- `version` in `pyproject.toml` is the release in preparation, without the `v`: now `0.5.0`. Nothing reads it at
  run time.

## Release

1. Merge every change of the release into `master` through a pull request, after `make qa`.
   - The last one makes `version` in `pyproject.toml` the release (then `uv lock`) and moves every `uses:`
     example of this action to it.
2. Actions → **Draft Release** → **Run workflow** on `master`, with `tag-name` `vX.Y.Z` and `from-tag-name` the
   tag of the last published release → `.github/workflows/release_draft.yml`
   - From the CLI: `gh workflow run release_draft.yml --ref master -f tag-name=vX.Y.Z -f from-tag-name=vX.Y.W`.
3. The workflow checks the tag, collects the release notes, tags the commit it runs on, then creates a draft release.
4. Review and edit the draft, then click **Publish release**.

- Run it from `master` only: the workflow does not check the branch, and callers pin the tag.
- The tag is pushed when the workflow runs, not when the draft is published; deleting a draft leaves its tag.
- If creating the draft fails, the tag stays and the run cannot be repeated. Release the next patch version.
