# Release Notes Presence Check

[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)

## Purpose

A GitHub Action that fails a pull request without release notes, or with a placeholder as its first bullet.
It runs on every pull request, so each merged change brings its own release-notes lines.

## Contents

- [Overview](#overview)
- [Usage](#usage)
- [Where next](#where-next)
- [Contributing](#contributing)
- [License](#license)
- [Contact](#contact)

## Overview

- Finds the release-notes title in the pull request description by a regular expression → [What passes](docs/action.md#what-passes)
- Requires a bullet list right under that title → [What passes](docs/action.md#what-passes)
- Fails while the first bullet is still a template placeholder, such as `TBD` → [What passes](docs/action.md#what-passes)
- Skips a pull request that carries a skip label, such as `no RN` → [Inputs](docs/action.md#inputs)
- Pairs with [generate-release-notes](https://github.com/AbsaOSS/generate-release-notes), which turns merged pull requests' bullets into release-notes text

## Usage

One job on pull requests, with `actions/setup-python` before the step ([Prerequisites](docs/action.md#prerequisites)):

```yaml
on:
  pull_request:
    types: [opened, synchronize, reopened, edited, labeled, unlabeled]

jobs:
  release-notes:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/setup-python@v7
        with:
          python-version: '3.14'
      - uses: AbsaOSS/release-notes-presence-check@v0.4.0
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        with:
          github-repository: ${{ github.repository }}
          pr-number: ${{ github.event.number }}
          title: "## [Rr]elease [Nn]otes"
          skip-labels: "no RN"
          skip-placeholders: "TBD"
```

The `edited` and `labeled` types re-run the check when the description or the labels change.

## Where next

| I want to… | Read |
|---|---|
| set every input, know what passes and read an error | [Action reference](docs/action.md) |
| set up the repository, run the gates, cut a release | [Developer guide](DEVELOPER.md) |
| contribute a change | [Contributing](CONTRIBUTING.md) |

## Contributing

Contributions are welcome. Bug reports, feature requests, and branch and pull request conventions:
[CONTRIBUTING.md](CONTRIBUTING.md).

## License

Licensed under the Apache License 2.0; see [LICENSE](LICENSE).

## Contact

Maintained by [ABSA Group Limited](https://github.com/AbsaOSS). Open a
[GitHub Issue](https://github.com/AbsaOSS/release-notes-presence-check/issues) for a bug or a feature request, or ask
in [GitHub Discussions](https://github.com/AbsaOSS/release-notes-presence-check/discussions).
