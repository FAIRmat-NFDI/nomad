# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

from nomad.datamodel import EntryArchive
from nomad.datamodel.metainfo.downloads import Download, Downloads
from nomad.utils import get_logger


def test_downloads_section_is_deprecated_noop(log_output):
    downloads = Downloads(
        downloads=[
            Download(
                url='https://example.org/archive.zip',
                output='archive.zip',
                extract=True,
            )
        ],
        mainfiles=['a/mainfile.out'],
        skip_download=False,
    )
    archive = EntryArchive(data=downloads)

    downloads.normalize(archive, get_logger(__name__))

    assert downloads.skip_download is True
    assert any(
        event['event']
        == 'Downloads archive sections are deprecated and ignored during processing.'
        for event in log_output.entries
    )
