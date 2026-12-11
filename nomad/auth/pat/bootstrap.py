# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

from nomad.common import now

from .application import PATService
from .mongo_repository import MongoPATRepository

pat_service = PATService(
    repository=MongoPATRepository(),
    clock=now,
)
