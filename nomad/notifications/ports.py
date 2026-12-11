# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

import datetime
from typing import Protocol

from .domain import NotificationRecord, NotificationSource


class NotificationRepository(Protocol):
    def upsert(self, notification: NotificationRecord) -> NotificationRecord: ...

    def delete_by_id(self, notification_id: str) -> bool: ...

    def list_for_user(
        self,
        *,
        user_id: str,
        source: NotificationSource | None,
        time: datetime.datetime,
        limit: int,
    ) -> list[NotificationRecord]: ...
