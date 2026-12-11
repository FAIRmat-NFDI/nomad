# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

import json
import os

import pytest

from nomad.config import config
from nomad.datamodel import Context, EntryArchive, EntryMetadata
from nomad.parsing.parser import ArchiveParser


def test_archive_parser(raw_files_function):
    archive_data = {
        'definitions': {
            'section_definitions': [
                {
                    'name': 'TestSection',
                    'base_sections': ['nomad.datamodel.data.EntryData'],
                    'quantities': [{'name': 'test_quantity', 'type': 'str'}],
                }
            ]
        },
        'data': {
            'm_def': '#/definitions/section_definitions/0',
            'test_quantity': 'test_value',
        },
    }

    mainfile = os.path.join(config.fs.tmp, 'test_mainfile.archive.json')
    with open(mainfile, 'w') as f:
        json.dump(archive_data, f)

    archive = EntryArchive()
    archive.m_context = Context()
    ArchiveParser().parse(mainfile, archive)

    # hack to set entry_id and upload_id for testing
    # they shall be properly set during normal processing
    package = archive.data.m_def.m_parent
    package.entry_id = 'my_entry_id'
    package.upload_id = 'my_upload_id'

    assert archive.data.m_to_dict() == archive_data['data']


def get_file_parameter():
    example_files = [
        'schema.archive.yaml',
        'schema.archive.json',
        'intra-entry.archive.json',
    ]
    path = os.walk(os.path.join(os.path.dirname(__file__), '../../examples/data'))
    for root, _, files in path:
        for file in files:
            if os.path.basename(file) in example_files:
                yield pytest.param(os.path.join(root, file), id=file)


@pytest.mark.parametrize('mainfile', get_file_parameter())
def test_example_data(mainfile, no_warn):
    archive = EntryArchive(
        metadata=EntryMetadata(upload_id='sample_id', entry_id='sample_entry_id')
    )
    archive.m_context = Context()
    ArchiveParser().parse(mainfile, archive)
    archive.m_to_dict()
