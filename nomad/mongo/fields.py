# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

from datetime import datetime
from typing import TYPE_CHECKING, Any

from mongoengine import DateTimeField

from nomad.utils import normalize_datetime_utc


class UTCDateTimeField(DateTimeField):
    """
    DateTimeField that normalizes values to UTC.

    Read:
    - returns timezone-aware UTC datetime
    """

    if TYPE_CHECKING:

        def __get__(self, instance: Any, owner: type[Any]) -> datetime | None: ...

        def __set__(self, instance: Any, value: datetime | None) -> None: ...

    def to_python(self, value):
        parsed = super().to_python(value)

        if isinstance(parsed, datetime):
            return normalize_datetime_utc(parsed)
        return parsed
