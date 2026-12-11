# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

import datetime

import pytest
from mongoengine import Document, StringField

from nomad.mongo.fields import UTCDateTimeField


@pytest.mark.parametrize(
    'value',
    [
        pytest.param(datetime.datetime(2026, 1, 1, 12, 0, 0), id='naive'),
        pytest.param(
            datetime.datetime(2026, 1, 1, 12, 0, 0, tzinfo=datetime.UTC),
            id='aware-utc',
        ),
    ],
)
def test_utc_datetime_field_is_timezone_aware_on_read(mongo_function, value):
    class _UTCFieldDoc(Document):
        meta = {'collection': 'utc_field_doc_test'}
        name = StringField()
        dt = UTCDateTimeField()

    doc = _UTCFieldDoc(
        name='tz-test',
        dt=value,
    )
    doc.save()

    loaded = _UTCFieldDoc.objects(id=doc.id).first()
    assert loaded is not None
    assert loaded.dt is not None
    assert loaded.dt.tzinfo is not None
