#
# Copyright 2024 ABSA Group Limited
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

"""
This module contains the Release Notes Presence Check action.
"""

import logging
import os
import re

from release_notes_presence_check.github_repository import GitHubRepository
from release_notes_presence_check.utils.gh_action import get_action_input, set_action_failed

logger = logging.getLogger(__name__)


class ReleaseNotesPresenceCheckAction:
    """
    Class to handle the Release Notes Presence Check action.
    """

    def __init__(self) -> None:
        """
        Initialize the action with the required inputs.

        @return: None
        """
        self.github_token: str = get_action_input("GITHUB_TOKEN", "")
        self.location: str = get_action_input("LOCATION", "body")
        self.title: str = get_action_input("TITLE", "[Rr]elease [Nn]otes:")
        raw_skip_labels_input: str = get_action_input("SKIP_LABELS", default="")
        self.skip_labels: list[str] = [label.strip() for label in raw_skip_labels_input.split(",") if label.strip()]
        raw_placeholder_input: str = get_action_input("SKIP_PLACEHOLDERS", default="")
        self.skip_placeholders: set[str] = {p for p in (item.strip() for item in raw_placeholder_input.split(",")) if p}

        self.__validate_inputs()

        self.pr_number: int = int(os.environ.get("INPUT_PR_NUMBER", default=""))
        self.owner, self.repo_name = os.environ.get("INPUT_GITHUB_REPOSITORY", default="").split("/")

    def run(self) -> tuple[bool, str]:
        """
        Run the action.

        @return: tuple[bool, str] - A tuple containing the status and message.
        """

        # get PR information
        repository: GitHubRepository = GitHubRepository(self.owner, self.repo_name, self.github_token)
        pr_data: dict = repository.get_pr_info(self.pr_number)

        # check skip labels presence
        labels: list[str] = [label.get("name", "") for label in pr_data.get("labels", [])]
        logger.debug("PR number: %s, labels: %s", self.pr_number, labels)
        for label in labels:
            if label in self.skip_labels:
                return True, f"Skipping release notes check because '{label}' label is present."

        # check release notes presence in defined location
        return self.__check_pr_body(pr_data.get("body", ""))

    def __check_pr_body(self, pr_body: str) -> tuple[bool, str]:
        """
        Check that the pull request body contains the release notes title followed by a bullet list.

        @param pr_body: The pull request body.
        @return: tuple[bool, str] - A tuple containing the status and message.
        """
        if len(pr_body.strip()) == 0:
            return False, "Error: Pull request description is empty."

        logger.debug("PR body: %s", pr_body)

        # Check if release notes tag is present
        if not re.search(self.title, pr_body):
            return False, f"Error: Release notes title '{self.title}' not found in pull request body."

        # remove empty lines from body
        pr_body_filtered = "\n".join(line for line in pr_body.split("\n") if line.strip())

        # Get line index of the release notes tag
        lines = pr_body_filtered.split("\n")
        release_notes_start_index = None
        for i, line in enumerate(lines):
            if re.search(self.title, line):
                release_notes_start_index = i + 1  # text after the tag line
                break

        # Check if there is content after the release notes tag
        if release_notes_start_index is None or release_notes_start_index >= len(lines):
            return False, "Error: No content found after the release notes tag."

        # Check if there is a bullet list directly under the release notes tag
        text_below_release_notes = lines[release_notes_start_index:]
        if not text_below_release_notes or not text_below_release_notes[0].strip().startswith(("-", "+", "*")):
            return False, "Error: No bullet list found directly under release notes tag."

        # Check for placeholder values at the start of the first bullet point
        first_bullet = text_below_release_notes[0]
        if any(
            re.match(rf"^\s*[-+*]\s*{re.escape(token)}(?![A-Za-z0-9_])", first_bullet)
            for token in self.skip_placeholders
        ):
            return False, "Error: Placeholder release notes found. Replace template values."

        return True, "Release Notes detected."

    def __validate_inputs(self) -> None:
        """
        Validate the required inputs. When the inputs are not valid, the action will fail.

        @return: None
        """
        error_detected = False

        if len(self.github_token) == 0:
            logger.error("Failure: GITHUB_TOKEN is not set correctly.")
            error_detected = True

        value = os.environ.get("INPUT_PR_NUMBER", default="")
        if len(value) == 0:
            logger.error("Failure: PR_NUMBER is not set correctly.")
            error_detected = True

        if not value.isdigit():
            logger.error("Failure: PR_NUMBER is not a valid number.")
            error_detected = True

        value = os.environ.get("INPUT_GITHUB_REPOSITORY", default="")
        if len(value) == 0:
            logger.error("Failure: GITHUB_REPOSITORY is not set correctly.")
            error_detected = True

        # expected format is "owner/repo": exactly one slash and both parts non-empty
        if value.count("/") != 1 or not all(value.split("/")):
            logger.error("Failure: GITHUB_REPOSITORY is not in the correct format.")
            error_detected = True

        if len(self.location) == 0:
            logger.error("Failure: LOCATION is not set correctly.")
            error_detected = True

        if self.location not in ["body"]:
            logger.error("Failure: LOCATION is not one of the supported values.")
            error_detected = True

        if len(self.title) == 0:
            logger.error("Failure: TITLE is not set correctly.")
            error_detected = True

        logger.debug("Input - `location`: %s", self.location)
        logger.debug("Input - `title`: %s", self.title)
        logger.debug("Input - `skip_labels`: %s", self.skip_labels)
        logger.debug("Input - `skip_placeholders`: %s", self.skip_placeholders)

        if error_detected:
            set_action_failed("Inputs validation failed.")
