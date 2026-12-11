# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

import time
from unittest.mock import Mock

import jwt
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from keycloak import KeycloakAuthenticationError

from nomad.auth.keycloak import Keycloak, KeycloakError
from nomad.datamodel import User


@pytest.fixture
def rsa_keys():
    """Generate private/public RSA keys for RS256 test tokens."""
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    public_key = private_key.public_key()

    public_pem = public_key.public_bytes(
        serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo
    )

    return private_key, public_pem


def test_basicauth_success(monkeypatch):
    kc = Keycloak()

    mock_client = Mock()
    mock_client.token.return_value = {
        'access_token': 'ACCESS',
        'refresh_token': 'REFRESH',
        'token_type': 'Bearer',
        'expires_in': 300,
    }

    monkeypatch.setattr(kc, '_Keycloak__oidc_client', mock_client)

    token = kc.basicauth('alice', 'password')

    assert token.access_token == 'ACCESS'
    assert token.refresh_token == 'REFRESH'
    assert token.token_type == 'Bearer'


def test_basicauth_failure(monkeypatch):
    kc = Keycloak()

    mock_client = Mock()
    mock_client.token.side_effect = KeycloakAuthenticationError('bad creds')

    monkeypatch.setattr(kc, '_Keycloak__oidc_client', mock_client)

    with pytest.raises(KeycloakError, match='bad creds'):
        kc.basicauth('alice', 'wrong')


def test_refresh_token(monkeypatch):
    kc = Keycloak()

    mock_client = Mock()
    mock_client.refresh_token.return_value = {
        'access_token': 'NEW',
        'refresh_token': 'NEW_REFRESH',
        'token_type': 'Bearer',
        'expires_in': 300,
    }

    monkeypatch.setattr(kc, '_Keycloak__oidc_client', mock_client)

    token = kc.refresh_token('OLD_REFRESH')

    assert token.access_token == 'NEW'
    assert token.token_type == 'Bearer'


def test_tokenauth_success(monkeypatch):
    kc = Keycloak()

    fake_payload = {
        'sub': 'user999',
        'preferred_username': 'alice',
        'email': 'a@example.com',
        'given_name': 'Alice',
        'family_name': 'Doe',
    }

    monkeypatch.setattr(kc, 'decode_access_token', lambda token: fake_payload)

    user = kc.tokenauth('TOKEN')

    assert isinstance(user, User)
    assert user.user_id == 'user999'
    assert user.username == 'alice'


def test_tokenauth_missing_sub(monkeypatch):
    kc = Keycloak()

    monkeypatch.setattr(kc, 'decode_access_token', lambda token: {'email': 'x@x.com'})

    with pytest.raises(KeycloakError, match='given token does not contain a user_id'):
        kc.tokenauth('TOKEN')


@pytest.mark.parametrize(
    'payload_factory, issuer_config, expected_cause',
    [
        # Expired token
        (
            lambda now: {
                'sub': 'user1',
                'exp': now - 1000,
                'iat': now - 2000,
                'iss': 'https://issuer.example',
            },
            'https://issuer.example',
            jwt.ExpiredSignatureError,
        ),
        # nbf (not before) in the future
        (
            lambda now: {
                'sub': 'user1',
                'nbf': now + 5000,
                'iat': now,
                'exp': now + 6000,
                'iss': 'issuer',
            },
            'issuer',
            jwt.ImmatureSignatureError,
        ),
        # Wrong issuer
        (
            lambda now: {
                'sub': 'user1',
                'iat': now,
                'exp': now + 300,
                'iss': 'WRONG-ISSUER',
            },
            'correct-issuer',
            jwt.InvalidIssuerError,
        ),
        # Ignore audience (success)
        (
            lambda now: {
                'sub': 'user123',
                'aud': 'BAD-AUD',
                'iat': now,
                'exp': now + 300,
                'iss': 'https://issuer.example',
            },
            'https://issuer.example',
            None,  # success expected
        ),
    ],
)
def test_decode_access_token_parametrized(
    monkeypatch, rsa_keys, payload_factory, issuer_config, expected_cause
):
    # Avoid xdist time drift
    NOW = int(time.time())

    kc = Keycloak()
    private_key, public_pem = rsa_keys

    monkeypatch.setattr(kc, '_Keycloak__public_keys', {'kid123': public_pem})
    monkeypatch.setattr(jwt, 'get_unverified_header', lambda t: {'kid': 'kid123'})

    class FakeOIDC:
        def well_known(self):
            return {'issuer': issuer_config}

    monkeypatch.setattr(kc, '_Keycloak__oidc_client', FakeOIDC())

    payload = payload_factory(NOW)

    token = jwt.encode(
        payload,
        private_key,
        algorithm='RS256',
        headers={'kid': 'kid123'},
    )

    # Success case
    if expected_cause is None:
        decoded = kc.decode_access_token(token)
        # only compare claims present in payload
        for k, v in payload.items():
            assert decoded[k] == v
        return

    # Failure case
    with pytest.raises(KeycloakError) as exc:
        kc.decode_access_token(token)
    assert isinstance(exc.value.__cause__, expected_cause)
