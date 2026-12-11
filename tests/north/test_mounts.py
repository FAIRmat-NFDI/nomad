# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

import os

import pytest

from nomad.app.v1.models.north import ReadMode, ToolModel
from nomad.files import StagingUploadFiles
from nomad.north import get_mounts
from nomad.processing import Upload


@pytest.mark.usefixtures('mongo_function', 'raw_files_function')
def test_get_mounts(user1):
    upload_id = 'test_upload_id'
    Upload.create(upload_id=upload_id, main_author=user1, upload_name='My project')
    upload_files = StagingUploadFiles(upload_id, create=True)
    tool = ToolModel(name='jupyter', image='image', mount_path='/home/jovyan')

    mounts = get_mounts(user1, tool)

    assert [mount.target for mount in mounts] == [
        '/home/jovyan/work',
        f'/home/jovyan/projects/{upload_id}',
    ]
    project_mount = mounts[1]
    assert project_mount.upload_id == upload_id
    assert project_mount.mode == ReadMode.rw
    assert project_mount.source == os.path.join(upload_files.external_os_path, 'raw')
