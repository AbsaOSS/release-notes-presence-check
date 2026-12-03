# Release Notes Presence Checker

- [Motivation](#motivation)
- [Impact to Users](#impact-to-users)
- [Requirements](#requirements)
- [Inputs](#inputs)
- [Usage](#usage)
- [Developer Guide](#developer-guide)
  - [Prerequisites](#prerequisites)
  - [Set Up the Environment](#set-up-the-environment)
  - [Quality Gates](#quality-gates)
  - [Run Action Locally](#run-action-locally)
- [Contribution Guidelines](#contribution-guidelines)
- [License Information](#license-information)
- [Contact or Support Information](#contact-or-support-information)

A GH action for validating the presence of release notes in pull requests.

## Motivation

This action is designed to help maintainers and contributors ensure that release notes are present in pull requests. It can be used to prevent common issues such as:
- Missing release notes
- Incomplete release notes
- Incorrect release note formats
- Release notes in the wrong location

## Impact to Users
The users are expected to provide the release notes in the pull request body. See example:
```markdown
Release Notes:                          .... also valid: ## Release Notes:
- 1st line of PR's release notes
- 2nd line of PR's release notes
```

This section can be placed anywhere in the pull request body. The action will search for the release notes based on the provided title text. _Hint:_ The title can be chapter name, the Markdown format tags are ignored.

## Requirements
- **GitHub Token**: A GitHub token with permission to fetch repository data such as Issues and Pull Requests.
- **Python 3.11+**: Set up Python 3.11 or newer in your workflow (e.g. with `actions/setup-python`) before calling the action.

The action uses only the Python standard library, so it installs nothing. No other setup is needed: your workspace, interpreter and `PATH` are not modified.

## Inputs

### `GITHUB_TOKEN`
- **Description**: Your GitHub token for authentication. Store it as a secret and reference it in the workflow file as secrets.GITHUB_TOKEN.
- **Required**: Yes

### `pr-number`
- **Description**: The pull request number to check for release notes. Example: `1`.
- **Required**: Yes

### `github-repository`
- **Description**: The GitHub repository to check for version tags. Example: `AbsaOSS/release-notes-presence-check`.
- **Required**: Yes

### `location`
- **Description**: The location of the release notes in the pull request.
- **Required**: No
- **Default**: `body`

### `title`
- **Description**: The title of the release notes in the pull request. Example without regex: `Release Notes:`, with regex: `[Rr]elease [Nn]otes:`.
- **Required**: No
- **Default**: `[Rr]elease [Nn]otes:`

### `skip-labels`
- **Description**: The labels to skip the release notes check. Example: `skip-release-notes`.
- **Required**: No
- **Default**: ``

### `skip-placeholders`
- **Description**: Comma-separated placeholder tokens (e.g., `TBD`, `ToDo`). This option allows using a PR template with a predefined “Release Notes” heading without causing automatic passes. If any placeholder appears at the start of the first release-notes bullet, the check fails, ensuring authors replace template text with real notes.
- **Required**: No
- **Default**: ``

## Usage

### Adding the Action to Your Workflow

See the default action step definition:

```yaml
- uses: actions/setup-python@v5.1.1
  with:
    python-version: '3.11'

- name: Release Notes Presence Check
  id: release_notes_presence_check
  uses: AbsaOSS/release-notes-presence-check@v0.4.0
  env:
    GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}  
  with:
    github-repository: ${{ github.repository }}
    pr-number: ${{ github.event.number }} 
    location: "body"
    title: "[Rr]elease [Nn]otes:"
    skip-labels: "skip-release-notes,no-release-notes"
    skip-placeholders: "TBD,ToDo"
```

## Developer Guide

### Prerequisites

- [uv](https://docs.astral.sh/uv/getting-started/installation/) manages Python, the virtual environment and dependencies. CI pins the uv version in its `setup-uv` step; the action itself does not use uv.
- GNU Make runs the quality gates. On Windows, use Git Bash or WSL.
- Python 3.11 or newer. uv uses an installed interpreter, or downloads one if none matches.

### Set Up the Environment

From the root of the project, run:

```shell
make setup
```

This creates `.venv` and installs the development dependencies exactly as pinned in `uv.lock`.
Run any tool in that environment with `uv run`, for example `uv run pytest tests/utils/test_logging_config.py`.

Development tools are declared in `[dependency-groups].dev` in `pyproject.toml`.
Keep `[project].dependencies` empty: the action runs on the caller's Python interpreter, so any runtime dependency would have to be installed in every workflow that calls it. Use the standard library instead.
After changing them, run `uv lock` and commit both `pyproject.toml` and `uv.lock`. Dependabot keeps both files up to date.

### Quality Gates

Every quality gate is a Make target. The `Test` workflow (`.github/workflows/test.yml`) runs the same targets on every pull request and fails on any violation.

| Gate             | Command                                         | Tool                                              |
|------------------|-------------------------------------------------|---------------------------------------------------|
| Linter           | `make lint`                                     | Ruff, rules configured in `[tool.ruff.lint]`      |
| Formatter        | `make format-check` (`make format` to reformat) | Ruff                                              |
| Security         | `make security`                                 | Ruff `S` rules (flake8-bandit)                    |
| Complexity       | `make complexity`                               | Ruff `C90` rules (mccabe, maximum complexity 10)  |
| Dependency audit | `make audit`                                    | `uv audit` against the OSV vulnerability database |
| Type checker     | `make typecheck`                                | mypy                                              |
| Unit tests       | `make test`                                     | pytest                                            |
| Coverage         | `make coverage`                                 | pytest-cov, minimum 80 %                          |

Run all gates before opening a pull request:

```shell
make check
```

- `make help` lists all targets.
- `make -k check` continues after a failing gate, so you see every failure in one run.
- `uv run ruff check --fix .` fixes many lint findings automatically.
- `uv run pytest --cov=. --cov-report=html tests/` writes an HTML coverage report to `htmlcov/index.html`.
- `uv audit` is still marked experimental in uv. The `audit` target enables it explicitly with `--preview-features audit-command`.

### Run Action Locally

Create a `*.sh` file in the project root (`run_me.sh` is ignored by git):

```bash
#!/bin/bash

# Check if GITHUB_TOKEN is set
if [ -z "$GITHUB_TOKEN" ]; then
  echo "Error: GITHUB_TOKEN environment variable is not set."
  exit 1
fi

# Set necessary environment variables
export INPUT_GITHUB_TOKEN="$GITHUB_TOKEN"
export INPUT_PR_NUMBER=109
export INPUT_GITHUB_REPOSITORY="AbsaOSS/generate-release-notes"
export INPUT_LOCATION="body"
export INPUT_TITLE="[Rr]elease notes:"
export INPUT_SKIP_LABELS="skip-release-notes,another-skip-label"
export INPUT_SKIP_PLACEHOLDERS="TBD,ToDo"

# Run the main script; uv creates .venv from uv.lock on first use
uv run python main.py
```

## Contribution Guidelines

We welcome contributions to the Version Tag Check Action! Whether you're fixing bugs, improving documentation, or proposing new features, your help is appreciated.

### How to Contribute
- **Submit Pull Requests**: Feel free to fork the repository, make changes, and submit a pull request. Please ensure your code adheres to the existing style and all tests pass.
- **Report Issues**: If you encounter any bugs or issues, please report them via the repository's [Issues page](https://github.com/AbsaOSS/version-tag-check/issues).
- **Suggest Enhancements**: Have ideas on how to make this action better? Open an issue to suggest enhancements.

Before contributing, please review our [contribution guidelines](https://github.com/AbsaOSS/version-tag-check/blob/master/CONTRIBUTING.md) for more detailed information.

## License Information

This project is licensed under the Apache License 2.0. It is a liberal license that allows you great freedom in using, modifying, and distributing this software, while also providing an express grant of patent rights from contributors to users.

For more details, see the [LICENSE](https://github.com/AbsaOSS/version-tag-check/blob/master/LICENSE) file in the repository.

## Contact or Support Information

If you need help with using or contributing to Generate Release Notes Action, or if you have any questions or feedback, don't hesitate to reach out:

- **Issue Tracker**: For technical issues or feature requests, use the [GitHub Issues page](https://github.com/AbsaOSS/version-tag-check/issues).
- **Discussion Forum**: For general questions and discussions, join our [GitHub Discussions forum](https://github.com/AbsaOSS/version-tag-check/discussions).
