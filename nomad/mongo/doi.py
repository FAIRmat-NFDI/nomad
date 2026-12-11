# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""
This module contains all functions necessary to manage DOI via datacite.org and its
MDS API (https://support.datacite.org/docs/mds-api-guide).
"""

import datetime

from mongoengine import Document, EmbeddedDocument, StringField

from nomad.datacite import (
    DoiRequestAttributes,
    create_doi,
    delete_doi,
    generate_dataset_target_url,
    generate_unique_doi_name,
    publish_doi,
)
from nomad.mongo.fields import UTCDateTimeField


class DOIException(Exception):
    """DOI-related errors, including errors with DataCite."""

    pass


# Collection name d_o_i (auto-generated)
# Only used for Dataset
class DOI(Document):
    doi = StringField(primary_key=True)
    url = StringField()
    metadata_url = StringField()  # unnecessary
    doi_url = StringField()  # unnecessary
    state = StringField()
    create_time = UTCDateTimeField()
    metadata_xml = StringField()  # unnecessary

    @staticmethod
    def create(id: str | None = None) -> 'DOI':
        """
        Creates a unique DOI with the NOMAD DOI prefix for a dataset or upload.

        This method does not save the document to allow discarding it instead.
        """
        if id is None:
            id = generate_unique_doi_name()

        doi = DOI()
        doi.create_time = datetime.datetime.now(datetime.UTC)
        doi.doi = id
        doi.state = 'created'
        doi.url = generate_dataset_target_url(doi.doi)

        return doi

    def create_draft(self, attributes: DoiRequestAttributes):
        """Registers DOI in DataCite. Only allowed for created DOIs."""
        assert self.state == 'created', (
            'can only create draft for dois with state created'
        )

        attributes.doi = self.doi
        attributes.url = self.url
        create_doi(attributes)

        self.state = 'draft'
        self.save()

    def delete(self, *args, **kwargs):
        """Deletes the DOI. Only allowed for created or draft."""
        assert self.state in ['created', 'draft'], (
            'can only delete dois with state created or draft'
        )

        if self.state == 'draft':
            delete_doi(self.doi)

        super().delete(*args, **kwargs)

    def make_findable(self):
        """Makes the DOI findable in DataCite.

        After this, the DOI cannot be modified or deleted anymore.
        """
        assert self.state == 'draft', 'can only make drafts findable'
        publish_doi(self.doi)

        self.state = 'findable'
        self.save()


class EmbeddedDOI(EmbeddedDocument):
    meta = {'strict': False}

    id = StringField(primary_key=True)
