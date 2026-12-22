# Action reference

## Purpose

This page is the action's full reference: what the runner needs, what passes, every input, the output and the errors.

Read before: [README](../README.md) · Next: [Developer guide](../DEVELOPER.md)

## Contents

- [Prerequisites](#prerequisites)
- [What passes](#what-passes)
- [Inputs](#inputs)
- [Outputs](#outputs)
- [Errors](#errors)

## Prerequisites

- Python 3.11 or later is on `PATH` as `python`; the caller prepares it with `actions/setup-python`
  - Below 3.11 the step fails before it reads the pull request.
- The step's environment has `GITHUB_TOKEN`: a token that can read the repository's pull requests
  - `secrets.GITHUB_TOKEN` with `pull-requests: read` is enough.
- The action uses only the Python standard library, so it installs nothing
  - It never changes the caller's workspace, interpreter or `PATH`.
  - `v0.4.0` differs: it creates `.venv` in the caller's workspace and installs its dependencies there with `pip`.
  - How it runs: [Action runtime](../DEVELOPER.md#action-runtime).
- It runs on Linux runners: its steps use bash and GNU `grep -P`

## What passes

A pull request passes when its description has the title, then a bullet list; with the default `title`:

```markdown
Release Notes:
- Fails a pull request whose first bullet is a placeholder.
- Accepts `+` and `*` bullets too.
```

- The title is the first line where the `title` regular expression matches, even inside a sentence or HTML comment.
  - Text around the match does not matter, but Markdown inside it does: `**Release Notes**:` misses the default.
  - `^` and `$` anchor to the whole description, not to a line; leave them out of `title`.
- The first non-empty line after the title starts with `-`, `+` or `*`.
- The first word of the first bullet is not a `skip-placeholders` token: with `TBD`, `- TBD: describe it` fails.
  - The word is the first run of ASCII letters, digits and `_` after the bullet marker; case matters.
  - With `TBD`, `- TBD-driven tests` fails too, while `- tbd`, `- **TBD**` and `- [ ] TBD` pass.
  - A token with any other character, such as `N/A`, never matches
    ([#120](https://github.com/AbsaOSS/release-notes-presence-check/issues/120)).
  - Later bullets are not checked.
- A pull request that carries a `skip-labels` label passes without a check.

## Inputs

| Input | Required | Default | Meaning |
|---|---|---|---|
| `pr-number` | yes | | the number of the pull request to check, such as `${{ github.event.number }}` |
| `github-repository` | yes | | the repository that holds the pull request, as `owner/repo` |
| `location` | no | `body` | where the release notes are; `body`, the description, is the only value |
| `title` | no | `[Rr]elease [Nn]otes:` | a Python regular expression that finds the title line |
| `skip-labels` | no | empty | comma-separated labels; a pull request with one of them passes unchecked |
| `skip-placeholders` | no | empty | comma-separated tokens; the check fails when the first bullet's first word is one |

- `skip-placeholders` ignores spaces around a comma; `skip-labels` does not.
  - Write `skip-labels` with no space after a comma
    ([#113](https://github.com/AbsaOSS/release-notes-presence-check/issues/113)).
- The default `title` needs a colon; for a template heading `## Release Notes`, set `title: "## [Rr]elease [Nn]otes"`.

## Outputs

The action sets no output; it passes or fails the step. Where a failed step shows its reason:

- A description that does not pass: in the log and as the step's error.
- Invalid inputs: in the log; the step's error says only `Inputs validation failed.`
- Any other failure: only in the log.

## Errors

| Message | Cause |
|---|---|
| `Python version is less than 3.11.0` | `python` on `PATH` is older than 3.11 |
| `Error: Pull request description is empty.` | the description is blank |
| a Python `AttributeError` traceback | GitHub reports no description, as `body: null` ([#119](https://github.com/AbsaOSS/release-notes-presence-check/issues/119)) |
| `Error: Release notes title '<title>' not found in pull request body.` | `title` finds no match in the description |
| `Error: No content found after the release notes tag.` | the title is the description's last non-empty line |
| `Error: No bullet list found directly under release notes tag.` | the first non-empty line after the title is no bullet |
| `Error: Placeholder release notes found. Replace template values.` | the first bullet's first word is a `skip-placeholders` token |
| `Failure: <INPUT> is not set correctly.` | `GITHUB_TOKEN`, `pr-number`, `github-repository`, `location` or `title` is empty |
| `Failure: PR_NUMBER is not a valid number.` | `pr-number` is not a number |
| `Failure: GITHUB_REPOSITORY is not in the correct format.` | `github-repository` is not `owner/repo` |
| `Failure: LOCATION is not one of the supported values.` | `location` is not `body` |
| `Inputs validation failed.` | at least one `Failure:` line precedes it |
| `Error fetching PR details. Status code: <code>` | GitHub refused the request: `401`, the token is invalid; `403` or `404`, the token cannot read the pull request, or `pr-number` or `github-repository` is wrong |
| `Error fetching PR details: <reason>` | the GitHub API did not answer: no connection, a DNS error or the 5-second timeout |
| a Python `re.error` traceback, named `re.PatternError` from Python 3.13 | `title` is not a valid regular expression |

- A `Failure:` line stops the step before it reads the pull request.
- `v0.4.0` has no `Error fetching PR details: <reason>` message: an unanswered request ends in a Python traceback.
