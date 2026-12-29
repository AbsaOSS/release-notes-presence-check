# How to Contribute?

## Purpose

This page is how to contribute: reporting a bug, proposing a feature, and naming and describing branches and pull
requests.

Read before: [README](README.md) · Next: [Developer guide](DEVELOPER.md)

## Contents

- [Identifying and Reporting Bugs](#identifying-and-reporting-bugs)
- [Proposing New Features](#proposing-new-features)
- [Contributing to Development](#contributing-to-development)
- [Branch Naming](#branch-naming)
- [PR Naming](#pr-naming)
- [PR Description](#pr-description)
- [Target Branches](#target-branches)
- [Review](#review)
- [Community and Communication](#community-and-communication)

## Identifying and Reporting Bugs

- Search the [GitHub Issues](https://github.com/AbsaOSS/release-notes-presence-check/issues) first: the bug may be reported already.
- Otherwise open an issue with the **Bug Report** form; the form sets the label.

## Proposing New Features

- Search the [GitHub Issues](https://github.com/AbsaOSS/release-notes-presence-check/issues) first: the feature may be requested already.
- Otherwise open an issue with the **Feature Request** form; the form sets the label.
- Give a concrete example: the input, and what must come out or happen.

## Contributing to Development

1. Pick an issue no one else works on, or file one first.
2. Fork the repository, or create a branch if you can push to it ([Branch Naming](#branch-naming)).
3. Write the code with its tests, and update the pages the change makes wrong. Sign every commit.
4. Run `make qa` ([Gates](DEVELOPER.md#gates)); CI runs the same gates.
5. Open a pull request ([PR Naming](#pr-naming), [PR Description](#pr-description), [Target Branches](#target-branches)).

## Branch Naming

A branch starts with an allowed prefix, then the issue number, then a short kebab-case scope:
`<prefix>/<issue>-<scope>`.

| Prefix | Use |
|---|---|
| `feature/` | new functionality and enhancements |
| `fix/` | bug fixes |
| `docs/` | documentation only |
| `chore/` | maintenance, CI, dependency bumps, refactoring without a behavior change |

Examples:
- `feature/128-add-hierarchy-support`
- `fix/567-handle-empty-input`
- `docs/203-improve-contribution-guide`
- `chore/91-update-ci-python-version`

## PR Naming

A PR title carries the issue number, in one of two forms: `#123: Title` or `123 - Title`.

## PR Description

The PR body has these sections, as the [PR template](.github/pull_request_template.md) gives them:

- **Overview**: what changed and why.
- **Release Notes**: one bullet per user-facing change, each on one line.
- **Related**: the issue with a closing keyword, such as `Closes #123` or `Fixes #123`.

`check-release-notes` fails while the first release-notes bullet still starts with the template's `TBD`; it does not
check later bullets. The label `no RN` skips the release notes, for a change users never see.

## Target Branches

A PR targets `master`, `support/*` or `release/*`.

## Review

- A code owner reviews and approves every pull request ([CODEOWNERS](.github/CODEOWNERS)).
- The reviewer checks the branch name, PR title and description; no check enforces them.
- A merge needs signed commits and passing checks ([CI](DEVELOPER.md#ci)); only squash merges are allowed.

## Community and Communication

Ask in the [GitHub Discussions](https://github.com/AbsaOSS/release-notes-presence-check/discussions) if you have a question or need
help.

Thanks! Your contributions help the AbsaOSS community grow.
