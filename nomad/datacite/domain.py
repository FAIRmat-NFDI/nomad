#
# Copyright The NOMAD Authors.
#
# This file is part of NOMAD. See https://nomad-lab.eu for further info.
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
