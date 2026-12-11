# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

from tests.normalizing.conftest import run_processing
from tests.paths import TEST_DATA_DIR


def test_h5_parser(raw_files_function, no_warn):
    directory = str(TEST_DATA_DIR / 'datamodel/metainfo/eln/h5')
    mainfile = 'h5.schema.archive.yaml'

    test_archive = run_processing(directory, mainfile)

    # assert archive
    assert len(test_archive.definitions.section_definitions) == 1
    assert test_archive.metadata.entry_type == 'Sample'
    assert test_archive.data.charge_density.shape == (18, 18, 18)
