# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

from mongoengine import DictField, Document, StringField

from nomad.mongo.fields import UTCDateTimeField


class Notification(Document):
    """Persisted notification inbox entry.

    Each document is a disposable, user-facing projection emitted by a source
    domain. It contains the data needed to render a notification without loading
    the source resource. It does not represent or control workflow state; that
    remains in the source domain and determines when this entry is emitted,
    replaced, or retracted.
    """

    id = StringField(primary_key=True)
    user_id = StringField(null=True)
    source = StringField(required=True, choices=('user', 'system'))
    notification_type = StringField(required=True)
    actor_user_id = StringField(null=True)
    data = DictField(default=dict)
    created_at = UTCDateTimeField(required=True)
    expires_at = UTCDateTimeField(required=True)

    meta = {
        'collection': 'notifications',
        'indexes': [
            ('user_id', 'source', '-created_at'),
            {'fields': ['expires_at'], 'expireAfterSeconds': 0},
        ],
    }
