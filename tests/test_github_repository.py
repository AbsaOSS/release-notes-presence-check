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
import http.client
import io
import urllib.error

import pytest

from release_notes_presence_check.github_repository import GitHubRepository

URLOPEN = "release_notes_presence_check.github_repository.urllib.request.urlopen"


def test_get_pr_info_returns_parsed_json(mocker):
    mock_urlopen = mocker.patch(URLOPEN)
    mock_urlopen.return_value.__enter__.return_value = io.BytesIO(b'{"body": "Release notes:\\n- fix"}')

    pr_info = GitHubRepository("owner", "repo", "fake_token").get_pr_info(42)

    assert pr_info == {"body": "Release notes:\n- fix"}
    request = mock_urlopen.call_args.args[0]
    assert request.full_url == "https://api.github.com/repos/owner/repo/pulls/42"
    assert request.get_header("Authorization") == "Bearer fake_token"
    assert mock_urlopen.call_args.kwargs["timeout"] == 5


def test_get_pr_info_fails_action_on_http_error(mocker, capsys):
    error = urllib.error.HTTPError("https://api.github.com", 404, "Not Found", None, None)
    mocker.patch(URLOPEN, side_effect=error)

    with pytest.raises(SystemExit) as exit_info:
        GitHubRepository("owner", "repo", "fake_token").get_pr_info(42)

    assert exit_info.value.code == 1
    assert capsys.readouterr().out == "::error::Failed to fetch PR #42 details: 404 Not Found\n"


@pytest.mark.parametrize(
    "error, reason",
    [
        (urllib.error.URLError("Name or service not known"), "URLError: <urlopen error Name or service not known>"),
        (TimeoutError("The read operation timed out"), "TimeoutError: The read operation timed out"),
        (http.client.IncompleteRead(b""), "IncompleteRead: IncompleteRead(0 bytes read)"),
    ],
)
def test_get_pr_info_fails_action_on_network_error(mocker, capsys, error, reason):
    mocker.patch(URLOPEN, side_effect=error)

    with pytest.raises(SystemExit) as exit_info:
        GitHubRepository("owner", "repo", "fake_token").get_pr_info(42)

    assert exit_info.value.code == 1
    assert capsys.readouterr().out == f"::error::Failed to fetch PR #42 details: {reason}\n"


def test_get_pr_info_fails_action_on_invalid_json(mocker, capsys):
    mock_urlopen = mocker.patch(URLOPEN)
    mock_urlopen.return_value.__enter__.return_value = io.BytesIO(b"<html>")

    with pytest.raises(SystemExit) as exit_info:
        GitHubRepository("owner", "repo", "fake_token").get_pr_info(42)

    assert exit_info.value.code == 1
    assert "::error::Failed to fetch PR #42 details: JSONDecodeError" in capsys.readouterr().out


def test_get_pr_info_does_not_print_token_of_invalid_header(mocker, capsys):
    mocker.patch(URLOPEN, side_effect=ValueError("Invalid header value b'Bearer fake\\ntoken'"))

    with pytest.raises(SystemExit):
        GitHubRepository("owner", "repo", "fake\ntoken").get_pr_info(42)

    output = capsys.readouterr().out
    assert "::error::Failed to fetch PR #42 details: ValueError" in output
    assert "fake" not in output
