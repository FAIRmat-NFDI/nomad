# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

import pytest

from nomad.auth.user_management import CentralUserManagement
from tests.fixtures.users import fake_user_uuid


@pytest.fixture(scope='function')
def user_management(api_v1):
    return CentralUserManagement('users')


@pytest.mark.parametrize(
    'query,count',
    [
        pytest.param('Sheldon', 1, id='exists'),
        pytest.param('Does not exist $%&#', 0, id='does-not-exist'),
    ],
)
def test_search_user(user_management, query, count):
    users = user_management.search_user(query)
    assert len(users) == count


@pytest.mark.parametrize(
    'key,value',
    [
        pytest.param('username', 'scooper', id='username'),
        pytest.param('email', 'sheldon.cooper@nomad-coe.eu', id='email'),
        pytest.param('user_id', fake_user_uuid(1), id='user_id'),
    ],
)
def test_get_user(user_management, key, value):
    user = user_management.get_user(**{key: value})
    assert user is not None
    assert getattr(user, key) == (value if key != 'email' else None)


def test_get_admin_user(monkeypatch, user_management):
    user = user_management.get_user(username='scooper')
    assert user is not None
    monkeypatch.setattr('nomad.config.services.admin_user_id', user.user_id)
    assert user.is_admin
