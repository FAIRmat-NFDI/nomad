# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

from datetime import UTC

import pytest
from pydantic import BaseModel

from nomad.models.common import UTCDateTime


@pytest.mark.parametrize(
    'value',
    [
        pytest.param('2026-01-02T03:04:05', id='naive-string'),
        pytest.param('2026-01-02T03:04:05+00:00', id='aware-string'),
    ],
)
def test_utc_datetime_field_alias_normalizes(value):
    class _Model(BaseModel):
        value: UTCDateTime

    model = _Model(value=value)
    assert model.value.tzinfo is not None
    assert model.value.utcoffset() == UTC.utcoffset(model.value)
