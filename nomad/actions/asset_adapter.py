# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""Filesystem asset implementation of the application asset port."""

from typing import Any

from nomad.actions.assets.models import ActionAssetPurpose
from nomad.actions.assets.service import (
    consume_staged_assets,
    extract_action_asset_refs,
    rollback_consumed_assets,
)


class ActionAssetAdapter:
    def has_assets(self, data: Any) -> bool:
        return bool(extract_action_asset_refs(data))

    async def consume(
        self,
        data: Any,
        *,
        user_id: str,
        instance_id: str,
        action_id: str | None = None,
        signal_fn_name: str | None = None,
    ) -> list[Any]:
        refs = extract_action_asset_refs(data)
        if not refs:
            return []
        return await consume_staged_assets(
            refs=refs,
            user_id=user_id,
            target_action_instance_id=instance_id,
            purpose=ActionAssetPurpose.ACTION_START
            if signal_fn_name is None
            else ActionAssetPurpose.ACTION_SIGNAL,
            **(
                {'action_id': action_id}
                if signal_fn_name is None
                else {'signal_fn_name': signal_fn_name}
            ),
        )

    async def rollback(self, receipt: list[Any]) -> None:
        if receipt:
            await rollback_consumed_assets(receipt)
