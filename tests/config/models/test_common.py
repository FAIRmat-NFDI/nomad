# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

import pytest

from nomad.config.models.config import Options


@pytest.mark.parametrize(
    'include, exclude, expected_keys',
    [
        pytest.param(['B', 'A'], None, ['B', 'A'], id='custom order'),
        pytest.param(['A', 'B'], ['A'], ['B'], id='exclude takes precedence'),
        pytest.param(['*'], None, ['A', 'B'], id='include all'),
        pytest.param(['A', 'B'], ['*'], [], id='exclude all'),
    ],
)
def test_options(include, exclude, expected_keys):
    options = Options(options={'A': 'A', 'B': 'B'}, include=include, exclude=exclude)
    assert options.filtered_keys() == expected_keys
