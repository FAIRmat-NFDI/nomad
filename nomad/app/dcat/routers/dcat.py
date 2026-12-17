# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

from datetime import date, datetime
from enum import StrEnum
from typing import Annotated

from elasticsearch.dsl import Q
from fastapi import APIRouter, Depends, HTTPException, Path, Query, status

from nomad import utils
from nomad.app.v1.models import Direction, HTTPExceptionModel, MetadataPagination
from nomad.app.v1.utils import create_responses
from nomad.search import search
from nomad.utils import strip

from ..common import rdf_response
from ..mapping import Mapping

router = APIRouter()


class APITag(StrEnum):
    DEFAULT = 'dcat'


logger = utils.get_logger(__name__)


_bad_id_response = (
    status.HTTP_404_NOT_FOUND,
    {
        'model': HTTPExceptionModel,
        'description': strip(
            """
        Dataset not found. The given id does not match any dataset."""
        ),
    },
)

_raw_response = (
    200,
    {
        'content': {'application/octet': {}},
        'description': 'The response. The returned content type depends on the format parameter.',
    },
)


def _get_catalog_modified() -> str | None:
    """Returns the latest processing time of all published entries."""
    pagination = MetadataPagination(
        page_size=1, order_by='last_processing_time', order=Direction.desc
    )
    entries = search(owner='public', pagination=pagination).data
    return entries[0]['last_processing_time'] if entries else None


@router.get(
    '/datasets/{entry_id}',
    tags=[APITag.DEFAULT],
    summary='Returns a DCAT dataset for a given NOMAD entry id.',
    responses=create_responses(_bad_id_response, _raw_response),
)
def get_dataset(
    entry_id: Annotated[str, Path(description='The unique NOMAD entry id.')],
    rdf_response=Depends(rdf_response),
):
    """Returns a DCAT dataset for a given NOMAD entry id."""

    results = search(owner='public', query=dict(entry_id=entry_id))
    if results.pagination.total == 0:
        raise HTTPException(
            status_code=_bad_id_response[0], detail=_bad_id_response[1]['description']
        )

    if results.data is None:
        raise HTTPException(
            status_code=_bad_id_response[0], detail=_bad_id_response[1]['description']
        )
    entry = results.data[0]

    mapping = Mapping()
    mapping.map_entry(entry)
    return rdf_response(mapping.g)


@router.get(
    '/catalog/',
    tags=[APITag.DEFAULT],
    summary='Returns a DCAT catalog of the published NOMAD entries.',
    responses=create_responses(_raw_response),
)
def get_catalog(
    after: Annotated[
        str | None, Query(description='return entries after the given entry_id')
    ] = None,
    modified_since: Annotated[
        datetime | date | None,
        Query(description='maximum entry time (e.g. upload time)'),
    ] = None,
    rdf_response=Depends(rdf_response),
):
    """Returns a DCAT catalog of the published NOMAD entries."""

    search_query = Q()
    if modified_since is not None:
        modified_clause = Q('range', upload_create_time=dict(gte=modified_since))
        modified_clause |= Q('range', last_edit_time=dict(gte=modified_since))
        modified_clause |= Q('range', last_processing_time=dict(gte=modified_since))
        search_query &= modified_clause

    pagination = MetadataPagination(page_after_value=after)

    search_response = search(owner='public', query=search_query, pagination=pagination)

    mapping = Mapping()
    mapping.map_catalog(
        search_response.data,
        total=search_response.pagination.total,
        after=after,
        modified_since=modified_since,
        slim=False,
        modified=_get_catalog_modified(),
    )
    return rdf_response(mapping.g)
