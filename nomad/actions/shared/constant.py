# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

from enum import StrEnum


class TaskQueue(StrEnum):
    CPU = 'cpu-task-queue'
    GPU = 'gpu-task-queue'
    NOMAD_INTERNAL_WORKFLOWS = 'nomad-internal-workflows-task-queue'
