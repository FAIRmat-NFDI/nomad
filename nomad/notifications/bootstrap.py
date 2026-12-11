# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

from nomad.common import now

from .application import NotificationService
from .mongo_repository import MongoNotificationRepository

notification_service = NotificationService(
    repository=MongoNotificationRepository(),
    clock=now,
)
