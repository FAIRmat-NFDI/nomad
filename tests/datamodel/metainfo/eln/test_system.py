# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

import os

from nomad.datamodel.context import ClientContext
from nomad.datamodel.data import User
from nomad.datamodel.datamodel import EntryArchive
from nomad.utils.exampledata import ExampleData
from tests.normalizing.conftest import run_normalize


def test_ensemble(raw_files_function, user1, mongo_function):
    directory = 'tests/data/datamodel/metainfo/eln'
    mainfile = 'test_ensemble.archive.yaml'
    upload_id = 'test_upload_id'
    data = ExampleData(main_author=user1)
    data.create_upload(upload_id=upload_id, published=False)
    context = ClientContext(local_dir=directory, upload_id=upload_id)

    test_archive = data.create_entry_from_file(
        upload_id=upload_id,
        mainfile=os.path.join(directory, mainfile),
        entry_archive=EntryArchive(m_context=context),
    )

    data.save(with_es=False)

    test_archive.metadata.main_author = User.m_from_dict(
        {
            'first_name': 'Sheldon',
            'last_name': 'Cooper',
            'affiliation': 'Humboldt-Universität zu Berlin',
        }
    )
    run_normalize(test_archive)

    # Check that entry type is the custom 'my_ensemble' class
    assert test_archive.metadata.entry_type == 'my_ensemble'
    # Check that sample id was generated correctly from the author metadata
    assert test_archive.data.lab_id == 'HUB_ShCo_19930101_My-ensemble'
