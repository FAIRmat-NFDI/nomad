# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

from collections.abc import Iterable
from typing import TYPE_CHECKING, BinaryIO

from nomad_ext.archive import (
    FileInfo,
    LazyReader,
    LazyWriter,
    combine,
    dump,
    is_archive_magic,
)

if TYPE_CHECKING:
    from typing import Any

v2_magic: bytes = b'nomad-archive-v2023'
v2_magic_len: int = len(v2_magic)


def check_archive_version(file_or_path: str | BinaryIO) -> int:
    from nomad.files import FSUtility

    magic_len = max(v2_magic_len, LazyWriter.magic_len())

    if isinstance(file_or_path, str):
        with FSUtility.open(file_or_path) as f:
            magic = f.read(magic_len)
    else:
        file_or_path.seek(0)
        magic = file_or_path.read(magic_len)
        file_or_path.seek(0)

    # v3 archives start with either `ARCHIVE_MAGIC` or the msglc `LEGACY_ARCHIVE_MAGIC`
    if is_archive_magic(magic[: LazyWriter.magic_len()]):
        return 3
    if magic.startswith(v2_magic):
        return 2
    return 1


def write_archive(path_or_file: str | BinaryIO, data: dict) -> None:
    from nomad.files import FSUtility

    if not isinstance(path_or_file, str):
        dump(path_or_file, data, backend='rust')
    else:
        dump(FSUtility.upath(path_or_file), data, backend='rust')


def combine_archive(target_fp, data: Iterable[tuple], *, fs=None):
    """Combine per-entry archives into ``target_fp``.

    ``fs`` selects the destination filesystem. When omitted, the historical
    ``FSUtility.upath`` mapping is used (public paths go to remote when
    ``protocol`` is set). Pack passes an explicit local filesystem for
    ``local_only`` / ``local_then_remote`` writes.
    """
    from nomad.files import FSUtility, PathObject

    def _kernel():
        for uuid, msg_fp in data:
            if not msg_fp:
                yield FileInfo(None, uuid, obj={})
            elif (
                msg_version := check_archive_version(msg_path := msg_fp.os_path)
            ) == 3:
                with (
                    FSUtility.open(msg_path) as file_obj,
                    LazyReader(file_obj, cached=False) as reader,
                ):
                    yield FileInfo(None, uuid, obj=reader[uuid])
            else:
                with read_archive(msg_path, detected_version=msg_version) as reader:
                    yield FileInfo(None, uuid, obj=to_json(reader[uuid]))

    os_path = getattr(target_fp, 'os_path', target_fp)
    if not isinstance(os_path, str):
        os_path = str(os_path)

    if fs is None:
        upath = FSUtility.upath(os_path)
        dest_fs, location = upath.fs, upath.path
    else:
        dest_fs = fs
        location = PathObject(os_path, fs=fs).location
    combine(location, _kernel(), fs=dest_fs, backend='rust')


def read_archive(file_or_path: str | BinaryIO, **kwargs):
    """
    Allows to read a msgpack-based archive.

    Arguments:
        file_or_path: A file path or file-like to the archive file that should be read. The
            respective file has to be closed by the user. The returned obj supports the
            'with' statement and has a 'close' method.

    Returns:
        A mapping (dict-like) that can be used to access the archive data. The mapping
        will lazily load data as it is used. The mapping needs to be closed or used within
        a 'with' statement to free the underlying file resource after use.
    """
    from nomad.files import FSUtility

    from .storage import ArchiveReader
    from .storage_v2 import ArchiveReader as ArchiveReaderNew

    archive_version = kwargs.pop('detected_version', None) or check_archive_version(
        file_or_path
    )

    if archive_version == 1:
        # todo: replace implementation to enable automatic conversion
        # if isinstance(file_or_path, str):
        #     from nomad.archive.converter import convert_archive
        #
        #     convert_archive(file_or_path, overwrite=True)
        #
        # return ArchiveReaderNew(file_or_path)
        return ArchiveReader(file_or_path)
    if archive_version == 2:
        return ArchiveReaderNew(file_or_path)
    if archive_version == 3:
        if isinstance(file_or_path, str):
            if (upath := FSUtility.upath(file_or_path)).exists():
                return LazyReader(upath, **kwargs)
        return LazyReader(file_or_path, **kwargs)

    # should not reach here
    raise NotImplementedError


_PRIMITIVE_TYPES = (str, int, float, bool)


def to_json(data: Any) -> Any:
    """Convert data into JSON-compatible Python data."""
    if data is None or type(data) in _PRIMITIVE_TYPES:
        return data

    if hasattr(data, 'to_json'):
        return data.to_json()

    if hasattr(data, 'to_obj'):
        return data.to_obj()

    # no need to convert build-in types
    return data
