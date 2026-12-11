# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

import pytest
from pydantic import ValidationError

from nomad.datamodel.data import Query
from nomad.metainfo.metainfo import MSection, Quantity


@pytest.mark.parametrize(
    'query,valid',
    [
        # 'and' query operator naming in serialization
        [
            {
                'query': {'and': [{'x': 'y'}, {'x': 'z'}]},
                'pagination': {'total': 0},
                'data': [],
            },
            True,
        ],
        # 'or' query operator naming in serialization
        [
            {
                'query': {'or': [{'x': 'y'}, {'x': 'z'}]},
                'pagination': {'total': 0},
                'data': [],
            },
            True,
        ],
        # invalid data
        [
            {'invalid': 'data'},
            False,
        ],
    ],
)
def test_query_normalization(query, valid):
    """Tests normalization in serialization + de-serialization."""

    def test(query):
        class TestSection(MSection):
            a = Quantity(type=Query)

        b = TestSection()
        b.a = query
        b.m_from_dict(b.m_to_dict())

    if valid:
        test(query)
    else:
        with pytest.raises(ValidationError):
            test(query)
