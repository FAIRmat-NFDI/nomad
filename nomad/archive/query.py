# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

import functools
import re
from collections.abc import Callable
from io import BytesIO
from typing import Any, TypeAlias

from nomad_ext.archive.reader import LazyList

from .storage import ArchiveDict, ArchiveList, ArchiveReader
from .storage_v2 import ArchiveList as ArchiveListNew
from .utils import read_archive, to_json

_query_archive_key_pattern = re.compile(r'^([\s\w\-]+)(\[([-?0-9]*)(:([-?0-9]*))?])?$')


GenericList: TypeAlias = LazyList | ArchiveListNew | ArchiveList | list


@functools.lru_cache(maxsize=1024)
def _fix_index(index, length):
    if index is None:
        return index

    return max(-length, index) if index < 0 else min(length, index)


@functools.lru_cache(maxsize=1024)
def _extract_key_and_index(match) -> tuple[str, tuple[int, int] | int]:
    key = match.group(1)

    # noinspection PyTypeChecker
    index: tuple[int, int] | int = None

    # check if we have indices
    if match.group(2) is not None:
        group = match.group(3)
        first_index = None if group == '' else int(group)

        if match.group(4) is None:
            index = first_index  # one item
        else:
            group = match.group(5)
            last_index = None if group == '' else int(group)
            index = (0 if first_index is None else first_index, last_index)

    return key, index


# @cached(thread_safe=False, max_size=1024)
def _extract_child(archive_item, prop, index) -> dict | list:
    archive_child = archive_item[prop]

    is_list = isinstance(archive_child, GenericList)

    if index is None and is_list:
        index = (0, None)
    elif index is not None and not is_list:
        raise ArchiveQueryError(f'cannot use list key on none list {prop}')

    if index is not None:
        length = len(archive_child)
        if isinstance(index, tuple):
            index = (_fix_index(index[0], length), _fix_index(index[1], length))
            if index[0] == index[1]:
                archive_child = [archive_child[index[0]]]
            else:
                archive_child = archive_child[index[0] : index[1]]
        else:
            archive_child = [archive_child[_fix_index(index, length)]]

    return archive_child


class ArchiveQueryError(Exception):
    """
    An error that indicates that an archive query is either not valid or does not fit to
    the queried archive.
    """

    pass


def query_archive(
    f_or_archive_reader: str | ArchiveReader | BytesIO, query_dict: dict, **kwargs
) -> dict:
    """
    Takes an open msg-pack based archive (either as str, reader, or BytesIO) and returns
    the archive as JSON serializable dictionary filtered based on the given required
    (query_dict) specification.

    Required example with some "required" (query_dict) features:

    .. code-block:: json
        {
            "results": "recursive-resolve-inplace",
            "workflow": {
                "final": "resolve"
            },
            "simulation": {
                "scc[-1]": {
                    "method": "recursive-resolve"
                    "system": {
                        "symmetry": "exclude",
                        "*": "include"
                    }
                    "dos": "recursive-include"
                }
            }
        }

    The different directives are:
        * include ('*' is an alias), includes whole subtree, resolves on a ref
        * recursive-resolve, includes whole subtree, resolves all refs recursively
        * recursive-resolve-inplace, includes whole subtree, resolves all refs recursively
            and replaces the ref with the resolved data
        * exclude (in combination with wildcard keys), replaces the value with null
    """

    if isinstance(f_or_archive_reader, ArchiveReader):
        return _filter_archive(query_dict, f_or_archive_reader, transform=to_json)

    if isinstance(f_or_archive_reader, BytesIO | str):
        with read_archive(f_or_archive_reader, **kwargs) as archive:
            return _filter_archive(query_dict, archive, transform=to_json)

    raise TypeError(f'{f_or_archive_reader} is neither a file-like nor ArchiveReader')


def _filter_archive(
    required: str | dict[str, Any],
    archive_item: dict | ArchiveDict | str,
    transform: Callable,
    result_root: dict | None = None,
    resolve_inplace: bool = False,
) -> dict:
    if archive_item is None:
        return None

    if isinstance(required, str):
        if required == 'exclude':
            return None

        if required == 'resolve':
            # TODO this requires to reflect on the definition to determine what are references!
            pass
        elif required in ['*', 'include']:
            pass
        else:
            raise ArchiveQueryError(f'unknown directive {required}')

        return transform(archive_item)

    if not isinstance(required, dict):
        raise ArchiveQueryError(
            'a value in required is neither dict not string directive'
        )

    if isinstance(archive_item, str):
        # The archive item is a reference, the required is still a dict, the references
        # needs to be resolved
        # TODO
        raise ArchiveQueryError(
            f'resolving references in non partial archives is not yet implemented'
        )

    result: dict[str, Any] = {}
    for key, val in required.items():
        # process array indices
        match = _query_archive_key_pattern.match(key)
        if match:
            key, index = _extract_key_and_index(match)
        elif key == '*':
            # TODO
            raise ArchiveQueryError('key wildcards not yet implemented')
        else:
            raise ArchiveQueryError(f'invalid key format: {key}')

        try:
            archive_child = _extract_child(archive_item, key, index)

            if isinstance(archive_child, GenericList):
                result[key] = [
                    _filter_archive(val, item, transform=transform)
                    for item in archive_child
                ]
            else:
                result[key] = _filter_archive(val, archive_child, transform=transform)

        except (KeyError, IndexError):
            continue

    return result
