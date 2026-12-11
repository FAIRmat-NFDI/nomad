# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

from fastapi import APIRouter

from . import actions, bundles, default
from .utils import (
    _check_upload_not_processing,
    _get_upload_with_write_access,
    entry_to_pydantic,
    get_upload_with_read_access,
    upload_to_pydantic,
)
from .models import (
    EntryProcData,
    EntryProcDataPagination,
    PaginationResponse,
    RawDirPagination,
    UploadProcData,
    UploadProcDataPagination,
    UploadProcDataQuery,
    UploadProcDataResponse,
)

router = APIRouter()
router.include_router(actions.router)
router.include_router(bundles.router)

for route in default.router.routes:
    router.routes.append(route)
