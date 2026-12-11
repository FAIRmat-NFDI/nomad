# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""Composition root for the Actions bounded context."""

from nomad.actions.application import ActionCreation, ActionService
from nomad.actions.asset_adapter import ActionAssetAdapter
from nomad.actions.mongo_repository import (
    MongoAsyncActionRepository,
    MongoSyncActionRepository,
)
from nomad.actions.plugin_adapter import PluginActionCatalog
from nomad.actions.ports import AsyncActionRepository, SyncActionRepository
from nomad.actions.workflow_adapter import (
    TemporalAsyncActionWorkflow,
    TemporalSyncActionWorkflow,
)

async_action_repository: AsyncActionRepository = MongoAsyncActionRepository()
sync_action_repository: SyncActionRepository = MongoSyncActionRepository()

creation = ActionCreation(PluginActionCatalog(), ActionAssetAdapter())
workflow = TemporalAsyncActionWorkflow()
action_service = ActionService(
    repository=sync_action_repository,
    workflow=TemporalSyncActionWorkflow(workflow),
    a_repository=async_action_repository,
    a_workflow=workflow,
    creation=creation,
)
