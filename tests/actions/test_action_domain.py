# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

import pytest

from nomad.actions.domain import (
    ActionNotRunningError,
    is_active_status,
    require_active_status,
)


@pytest.mark.parametrize('status', ['PENDING', 'RUNNING'])
def test_active_action_status(status):
    assert is_active_status(status)
    require_active_status(status)


@pytest.mark.parametrize(
    'status', ['COMPLETED', 'FAILED', 'CANCELED', 'TERMINATED', 'TIMED_OUT', 'UNKNOWN']
)
def test_inactive_action_status_cannot_be_stopped(status):
    assert not is_active_status(status)
    with pytest.raises(ActionNotRunningError, match='Action is not running'):
        require_active_status(status)
