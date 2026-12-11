# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

import asyncio

import pytest

from tests.normalizing.conftest import run_processing


@pytest.mark.asyncio
async def test_processing(temporal_worker, raw_files_function, no_warn):
    directory = 'tests/data/datamodel/metainfo/eln/structure_file'
    mainfile = 'structure_file.archive.json'
    mainfile_schema = 'eln_with_structure.schema.archive.yaml'

    async with temporal_worker():
        test_archive_schema = await asyncio.to_thread(
            lambda: run_processing(directory, mainfile_schema)
        )
        test_archive = await asyncio.to_thread(
            lambda: run_processing(directory, mainfile)
        )
        # assert archive for schema and solar cell entry
        assert len(test_archive_schema.definitions.section_definitions) == 1
        assert len(test_archive.results.material.chemical_formula_reduced) > 0
