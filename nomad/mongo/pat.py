# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

from mongoengine import BooleanField, Document, ListField, StringField
from mongoengine.queryset import QuerySetManager

from nomad.common import now
from nomad.config import config
from nomad.mongo.fields import UTCDateTimeField


class PAT(Document):
    """
    A MongoDB document for storing personal access token (PAT).
    """

    objects = QuerySetManager()

    # Metadata
    name = StringField(required=True)
    description = StringField()

    # Security
    user_id = StringField(required=True)
    token_digest = StringField(required=True, unique=True, min_length=64, max_length=64)
    scopes = ListField(StringField())

    # Lifecycle
    revoked = BooleanField(default=False)
    revoked_at = UTCDateTimeField()
    expired_at = UTCDateTimeField()
    created_at = UTCDateTimeField(default=now)
    updated_at = UTCDateTimeField(default=now)
    last_used_at = UTCDateTimeField()

    meta = {
        'collection': 'personal_access_tokens',
        'indexes': [
            ('user_id', '-created_at'),
            # Auto-delete expired/revoked tokens after set time
            {
                'fields': ['expired_at'],
                'expireAfterSeconds': config.auth.pat_pruning_time * 86400,
            },
            {
                'fields': ['revoked_at'],
                'expireAfterSeconds': config.auth.pat_pruning_time * 86400,
            },
        ],
    }
