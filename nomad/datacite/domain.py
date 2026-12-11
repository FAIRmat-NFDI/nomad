# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""Business rules for assigning DataCite DOIs."""


class ProjectTitleRequiredError(ValueError):
    """A project cannot receive a DOI without a nonblank title."""


def validate_project_title(title: str | None) -> None:
    """Raise ProjectTitleRequiredError if the title is missing or blank."""
    if title is None or not title.strip():
        raise ProjectTitleRequiredError(
            'A project title is required to assign a DOI. '
            'Please give the project a title and try again.'
        )
