# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

from datetime import datetime

from nomad.common import now
from nomad.metainfo import Category, MCategory, MSection, Quantity, Section, SubSection
from nomad.metainfo.elasticsearch_extension import Elasticsearch


def default_datetime(archive) -> datetime:
    """
    The fallback for datetimes that a normalizer fills in when the user left them
    empty. Returns the creation time of the entry, so that the value stays the same
    when the entry is reprocessed, e.g. after an edit that only writes the changed
    fields to the raw file. Falls back to the current time outside of processing.
    """
    metadata = getattr(archive, 'metadata', None)
    entry_create_time = getattr(metadata, 'entry_create_time', None)
    return entry_create_time or now()


class FastAccess(MCategory):
    """
    Used to mark archive objects that need to be stored in a fast 2nd-tier storage medium,
    because they are frequently accessed via archive API.

    If applied to a sub_section, the section will be added to the fast storage. Currently
    this only works for *root* sections that are sub_sections of `EntryArchive`.

    If applied to a reference types quantity, the referenced section will also be added to
    the fast storage, regardless if the referenced section has the category or not.
    """

    m_def = Category()


class ProvenanceTracker(MSection):
    m_def = Section(
        description="""
        Contains semantically labelled provenance information.
        To be stored under PropertySection.provenance or children.
        """,
    )

    label = Quantity(
        type=str,
        shape=[],
        description="""
        Class or type of the provenance.
        Can be used to add further description to the provenance.
        """,
        a_elasticsearch=Elasticsearch(),
    )


class PropertySection(MSection):
    m_def = Section(
        description="""
        Base class for that can be used to attach a specific methodology to a
        physical property.
        """,
    )

    provenance = SubSection(sub_section=ProvenanceTracker.m_def, repeats=False)
