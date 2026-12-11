# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

import pytest
from fastapi.testclient import TestClient

from nomad.app.main import app
from nomad.auth.tokens import generate_simple_token, generate_upload_token
from nomad.datamodel import User


def create_auth_header(token: str):
    return {'Authorization': f'Bearer {token}'}


@pytest.fixture(scope='module')
def app_token_auth(user1: User):
    app_token = generate_simple_token(user1.user_id, expires_in=3600)
    return create_auth_header(app_token)


@pytest.fixture(scope='session')
def auth_headers(users_dict):
    """Return a dict: user label -> auth header.

    The key 'invalid' contains an invalid header.
    The key 'empty' contains an empty header.
    The key None contains None.
    """
    headers = {
        label: create_auth_header(token=user.user_id)
        for label, user in users_dict.items()
    }
    headers['empty'] = {}
    headers['invalid'] = create_auth_header(token='invalid.bearer.token')
    headers[None] = None
    return headers


@pytest.fixture(scope='session')
def upload_tokens(users_dict):
    """Return a dict: user label -> upload token.

    The key 'invalid' contains an invalid token.
    The key 'empty' contains an empty token.
    The key None contains None.
    """
    headers = {label: generate_upload_token(user) for label, user in users_dict.items()}
    headers['empty'] = {}
    headers['invalid'] = 'invalid.upload.token'
    headers[None] = None
    return headers


@pytest.fixture(scope='session')
def client(monkeysession):
    return TestClient(app, base_url='http://testserver/')
