# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""Compatibility facade for NOMAD file-storage utilities.

Implementation is organized by filesystem primitives, streaming sources, and uploads.
"""

from .filesystem import (
    DirectoryObject,
    FSUtility,
    PathObject,
    _ReadStats,
    _TimedReadFile,
    _versioned_archive_file_object,
    bundle_info_filename,
    empty_archive_file_size,
    empty_hdf5_file_size,
    empty_zip_file_size,
    logger,
    measure_fs_reads,
    mkdtemp,
)
from .sources import (
    BrowsableFileSource,
    CombinedFileSource,
    DiskFileSource,
    FileSource,
    StandardJSONDecoder,
    StreamedFile,
    StreamedFileSource,
    ZipFileSource,
    _disk_file_source,
    create_zipstream,
    create_zipstream_async,
    json_to_streamed_file,
    zipfile,
)
from .uploads import (
    PublicUploadFiles,
    RawDirPage,
    RawPathInfo,
    RawPathReader,
    StagingUploadFiles,
    UploadFiles,
    ZipRawPathReader,
    _RawEntry,
    _toc_cache,
    _zip_cache,
    clear_index_caches,
)
from nomad_ext.archive.reader import LazyReader
from .index_cache import object_identity

__all__ = [
    'BrowsableFileSource',
    'CombinedFileSource',
    'DirectoryObject',
    'DiskFileSource',
    'FSUtility',
    'FileSource',
    'LazyReader',
    'PathObject',
    'PublicUploadFiles',
    'RawDirPage',
    'RawPathInfo',
    'RawPathReader',
    'StandardJSONDecoder',
    'StagingUploadFiles',
    'StreamedFile',
    'StreamedFileSource',
    'UploadFiles',
    'ZipFileSource',
    'ZipRawPathReader',
    '_toc_cache',
    '_zip_cache',
    'bundle_info_filename',
    'clear_index_caches',
    'create_zipstream',
    'create_zipstream_async',
    'empty_archive_file_size',
    'empty_hdf5_file_size',
    'empty_zip_file_size',
    'json_to_streamed_file',
    'measure_fs_reads',
    'mkdtemp',
    'zipfile',
]
