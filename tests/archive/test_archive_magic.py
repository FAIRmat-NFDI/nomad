# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""Archives with the new `nomad-archive-v3` magic and the legacy msglc magic."""

import io

import pytest
from nomad_ext.archive import (
    ARCHIVE_MAGIC,
    LEGACY_ARCHIVE_MAGIC,
    FileInfo,
    LazyWriter,
    combine,
    dump,
)

from nomad.archive.utils import check_archive_version, read_archive, to_json
from nomad.config import config
from nomad.config.models.config import Archive
from nomad.files.archive_toc import build_archive_toc_index


@pytest.fixture
def restore_archive_config():
    """Restore the archive settings of the loaded NOMAD config after the test."""
    yield
    config.archive.initialize(tmp_dir=config.fs.tmp)


def _dump(data: dict, magic: bytes) -> io.BytesIO:
    LazyWriter.set_magic(magic)
    try:
        buffer = io.BytesIO()
        dump(buffer, data, backend='rust')
    finally:
        config.archive.initialize(tmp_dir=config.fs.tmp)
    buffer.seek(0)
    return buffer


def test_nomad_writes_the_legacy_magic_by_default():
    assert config.archive.write_legacy_magic is True
    assert LazyWriter.magic == LEGACY_ARCHIVE_MAGIC


@pytest.mark.parametrize(
    'write_legacy_magic, magic',
    [(True, LEGACY_ARCHIVE_MAGIC), (False, ARCHIVE_MAGIC)],
)
def test_write_legacy_magic_selects_the_magic(
    restore_archive_config, write_legacy_magic, magic
):
    Archive(write_legacy_magic=write_legacy_magic).initialize(tmp_dir=config.fs.tmp)
    buffer = io.BytesIO()
    dump(buffer, {'entry': {'value': 1}}, backend='rust')
    assert buffer.getvalue().startswith(magic)


@pytest.mark.parametrize('magic', [ARCHIVE_MAGIC, LEGACY_ARCHIVE_MAGIC])
def test_both_magics_are_v3(magic):
    data = {'entry': {'results': {'value': 42}}}
    archive = _dump(data, magic)
    assert check_archive_version(archive) == 3
    with read_archive(archive) as reader:
        assert to_json(reader['entry']) == data['entry']


def test_combined_archive_with_mixed_magics():
    entries = {
        'legacy': _dump({'legacy': {'value': 1}}, LEGACY_ARCHIVE_MAGIC),
        'new': _dump({'new': {'value': 2}}, ARCHIVE_MAGIC),
    }
    target = io.BytesIO()
    combine(target, [FileInfo(buffer, name) for name, buffer in entries.items()])
    target.seek(0)

    assert check_archive_version(target) == 3
    index = build_archive_toc_index(target)
    assert index is not None
    assert set(index.entries) == {'legacy', 'new'}
    with read_archive(target) as reader:
        assert to_json(reader['legacy']['legacy']) == {'value': 1}
        assert to_json(reader['new']['new']) == {'value': 2}
