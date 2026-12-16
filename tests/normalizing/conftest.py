# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

import uuid

from nomad.datamodel.context import ServerContext
from nomad.datamodel.datamodel import EntryArchive, EntryMetadata
from nomad.datamodel.metainfo import simulationworkflowschema  # noqa: F401
from nomad.normalizing import normalizers
from nomad.parsing.parser import ArchiveParser
from nomad.processing.data import Upload
from nomad.utils import get_logger
from tests.test_files import create_test_upload_files


def run_normalize(entry_archive: EntryArchive) -> EntryArchive:
    for normalizer_class in normalizers:
        normalizer = normalizer_class(entry_archive)
        normalizer.normalize(logger=get_logger(__name__))
    return entry_archive


def run_processing(directory, mainfile):
    # create upload with example files
    upload_id = f'test_upload_id_{uuid.uuid4().hex[:8]}'
    upload_files = create_test_upload_files(
        upload_id, published=False, raw_files=directory
    )
    upload = Upload(upload_id=upload_id)

    # parse
    parser = ArchiveParser()
    context = ServerContext(upload=upload)
    test_archive = EntryArchive(
        m_context=context,
        metadata=EntryMetadata(
            upload_id=upload_id,
            entry_id=f'sample_id_{uuid.uuid4().hex[:8]}',
            mainfile=mainfile,
        ),
    )
    parser.parse(upload_files.raw_file_object(mainfile).os_path, test_archive)
    run_normalize(test_archive)
    return test_archive
