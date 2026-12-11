# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

import runpy

from nomad.utils.exampledata import ExampleData
from tests.normalizing.conftest import run_normalize
from tests.parsing.test_parsing import run_singular_parser
from tests.paths import EXAMPLES_DIR, TEST_DATA_DIR


def test_archive_query(
    async_api_v1,
    elastic_function,
    raw_files_function,
    mongo_function,
    user1,
    capsys,
):
    mainfile = str(TEST_DATA_DIR / 'examples/archive_query_vasprun.xml.gz')
    archive = run_singular_parser('parsers/vasp', mainfile)
    run_normalize(archive)
    archive.metadata.apply_archive_metadata(archive)

    data = ExampleData(main_author=user1)
    data.create_upload('test_upload_id', published=True)
    data.create_entry(upload_id='test_upload_id', entry_archive=archive)
    data.save()

    runpy.run_path(str(EXAMPLES_DIR / 'archive/archive_query.py'))

    captured = capsys.readouterr()
    assert captured.err == ''
    assert 'CaO4Ti2' in captured.out
