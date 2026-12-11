# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

from mongoengine.document import EmbeddedDocument
from mongoengine.fields import DateTimeField, DictField


class IncludedEntries(EmbeddedDocument):
    meta = {'strict': False}

    query = DictField()
    timestamp = DateTimeField()
