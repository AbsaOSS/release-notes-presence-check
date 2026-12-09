# Release Notes Presence Check: developer guide

## Purpose

This page is how to change this repository: setup, the quality gates, a local run, how the action runs, what CI
runs, how a release is versioned and cut, and the page rules.

Read before: [README](README.md) · Next: [Contributing](CONTRIBUTING.md)

## Contents

- [Setup](#setup)
- [Gates](#gates)
- [Run locally](#run-locally)
- [Action runtime](#action-runtime)
- [CI](#ci)
- [Versioning](#versioning)
- [Release](#release)
- [Writing documentation](#writing-documentation)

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
| `test.yml` | every pull request | `Quality Gates`: `make -k qa` on Python 3.11; `Action Smoke Test`: the action through `uses: ./`; then `QA Gate` over both |
| `check-pr-requirements.yml` | every pull request but Dependabot's | `PR Requirements`: the rules of [CONTRIBUTING.md](CONTRIBUTING.md) |
| `check_pr_release_notes.yml` | pull requests to `master` | `check-release-notes`: release notes present and the first bullet not the `TBD` placeholder |
| `link-check.yml` | pushes to `master`, pull requests | lychee over the changed Markdown files: links and anchors |
| `release_draft.yml` | manual, from `master` | the tag, the release notes and a draft release ([Release](#release)) |
| `dependabot.yml` | Dependabot's pull requests | approval and auto-merge |
| `aquasec-night-scan.yml` | nightly, manual | an Aqua security scan through the organization's reusable workflow and secrets |

- `QA Gate` needs every other `test.yml` job and fails when one fails or is cancelled; a skipped job passes.
  - Why: it always reports, so the ruleset names one test check, and a new job joins it through `needs`.
- The `master` ruleset requires `QA Gate`, `PR Requirements` and `check-release-notes`.
  - Dependabot's skip of `PR Requirements` reports success, so its pull requests still merge.
- Every `uses:` is pinned to a full commit SHA, with the version in a trailing comment.
- Every `runs-on` in this repository is `ubuntu-26.04`, not `ubuntu-latest`.
  - Why: a new runner image then arrives as a reviewed pull request, not unannounced.
  - The Aqua scan is the exception: the organization's reusable workflow runs it on `ubuntu-latest`.
- The PR rules live in `CONTRIBUTING.md`, `.github/pull_request_template.md` and the two PR workflows: change them
  together.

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
   previous tag → `.github/workflows/release_draft.yml`
   - From the CLI: `gh workflow run release_draft.yml --ref master -f tag-name=vX.Y.Z -f from-tag-name=vX.Y.W`.
3. The workflow checks that the tag is well formed and a valid increment, tags the head of `master` and pushes the
   tag, collects the release notes, then creates a draft release.
4. Review and edit the draft, then click **Publish release**.

- The workflow fails unless it runs from `master` → `.github/workflows/release_draft.yml::Run only from master`
  - Why: callers pin the tag, so it must name a reviewed commit.
- The tag is pushed when the workflow runs, not when the draft is published.
  - Why: deleting a draft leaves its tag; a wrong release is followed by the next patch, never by a moved tag.
- A run that fails after the tag is pushed is run again, with **Re-run jobs** or a new dispatch with the same inputs;
  it resumes from that tag → `.github/workflows/release_draft.yml::Look for the tag of an earlier run`
  - It resumes only while the tag points at the commit the run started on and has no published release; otherwise it
    fails and the next patch is released.
  - **Re-run jobs** keeps the commit of the failed run, even after `master` has moved. A new dispatch starts on the
    current head of `master`, so after `master` has moved it fails.
- Each merged pull request gives the bullet lines right under its `## Release Notes` heading.
- The first non-empty line that is no bullet ends them: a wrapped bullet loses its rest, and all later bullets.
- An issue or pull request labelled `no RN`, `duplicate`, `invalid`, `wontfix`, `operative`, `spike` or `pointer` gives
  nothing, even when it carries another label such as `bug`.
  - Why: a hidden chapter hides only itself; the record would still reach the chapters of its other labels.
- The chapters follow the labels the issue forms set.

## Writing documentation

These rules hold for every page: `README.md`, `CONTRIBUTING.md`, `DEVELOPER.md` and every page under `docs/`. This
section is their only copy; they follow the
[living-doc page rules](https://github.com/AbsaOSS/living-doc/blob/master/CONTRIBUTING.md#writing-documentation).

### Pages

| Page | Holds |
|---|---|
| `README.md` | the entry: what the action does, an overview, one usage step, the inputs and outputs at a glance, where next |
| `docs/action.md` | the action reference: prerequisites, every input and output, the errors; the only page that defines an input or output |
| `docs/<topic>.md` | one topic in depth, such as a specification or a feature guide |
| `CONTRIBUTING.md` | issues, branches and pull requests |
| `DEVELOPER.md` | setup, gates, local run, CI, versioning, release and these rules |

- One fact, one page: a fact is defined on one page; other pages name it and link.
- A moved page keeps a redirect stub at its old path: its `# Title`, a blank line and one
  ``Moved to [`<path>`](<link>).`` line. No page links a stub.

### Every page

1. `# Title`.
2. `## Purpose`: one to three sentences on what the page is for; then `Read before:` and `Next:` links where the page
   sits on a reading path. `README.md`'s Purpose says what the action does instead.
3. `## Contents`: one `- [title](#chapter)` line for each other `##` chapter, and nothing else.
4. Only the parts the page needs.

### Parts

| Part | Form |
|---|---|
| Fact or decision list | one line per item |
| Option list | every option with a one-line meaning; complete |
| Why | one indented `Why:` line under a rule, at most 20 words |
| Example | at most 20 lines |
| Prose | only in Purpose and one-line list lead-ins; a block is at most four lines |
| Language | sentences of at most 20 words; active voice; one term per idea |

- Nothing planned is described as available.
- The limits are targets: exceed one only with a reason, in an `<!-- over limit: <reason> -->` comment next to it.

### Checks

| Check | Where |
|---|---|
| links and their anchors resolve, in the changed Markdown files | `.github/workflows/link-check.yml` |

To add a page: put it under `docs/`, give it Purpose and Contents, and link it from `README.md` § Where next.
