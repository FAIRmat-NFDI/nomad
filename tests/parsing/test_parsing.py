# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

import gzip
import json
import os
from unittest.mock import MagicMock, patch

import pytest

from nomad import utils
from nomad.datamodel import EntryArchive
from nomad.parsing import MatchingParser, MatchingParserInterface
from nomad.parsing.parsers import match_parser, parser_dict, run_parser
from nomad.utils import dump_json


def create_reference(data, pretty):
    if pretty:
        return json.dumps(data, indent=2)
    else:
        return json.dumps(data, separators=(',', ':'))


def assert_parser_dir_unchanged(previous_wd, current_wd):
    """Assert working directory has not been changed from parser."""
    assert previous_wd == current_wd


def run_singular_parser(parser_name, mainfile) -> EntryArchive:
    """Runs a singular parser (a parser which creates no child entries) and adds metadata."""
    parser = parser_dict[parser_name]
    assert not parser.creates_children
    archives = run_parser(mainfile, parser, logger=utils.get_logger(__name__))
    return add_metadata(archives[0], parser_name=parser_name)


@pytest.fixture
def parsed_template_example() -> EntryArchive:
    return run_singular_parser('parsers/template', 'tests/data/templates/template.json')


def parse_file(parser_name_and_mainfile) -> EntryArchive:
    parser_name, mainfile = parser_name_and_mainfile
    return run_singular_parser(parser_name, mainfile)


def add_metadata(entry_archive: EntryArchive, **kwargs) -> EntryArchive:
    entry_metadata = entry_archive.metadata
    entry_metadata.upload_id = 'test_upload_id'
    entry_metadata.entry_id = 'test_entry_id'
    entry_metadata.entry_hash = 'test_entry_hash'
    entry_metadata.mainfile = 'test/mainfile.txt'
    entry_metadata.m_update(**kwargs)
    return entry_archive


@pytest.mark.parametrize(
    (
        'parser_options',
        'matching_name',
        'matching_content',
        'unmatching_name',
        'unmatching_content',
        'unmatching_options',
        'compressed',
    ),
    [
        pytest.param(
            {'mainfile_name_re': r'.*\.nomad-test'},
            'example.nomad-test',
            b'test content',
            'example.txt',
            b'test content',
            None,
            False,
            id='filename',
        ),
        pytest.param(
            {'mainfile_mime_re': r'application/json'},
            'example.json',
            b'{"key": "value"}',
            'example.bin',
            b'\x00\x01\x02',
            None,
            False,
            id='mime',
        ),
        pytest.param(
            {'mainfile_contents_re': r'expected content'},
            'example.txt',
            b'expected content',
            'other.txt',
            b'other content',
            None,
            False,
            id='text-content',
        ),
        pytest.param(
            {
                'mainfile_binary_header': b'NOMAD',
                'mainfile_mime_re': r'.*',
            },
            'example.bin',
            b'NOMAD binary content',
            'other.bin',
            b'OTHER binary content',
            None,
            False,
            id='binary-header',
        ),
        pytest.param(
            {
                'mainfile_binary_header_re': rb'^NOMAD',
                'mainfile_mime_re': r'.*',
            },
            'example.bin',
            b'NOMAD binary content',
            'other.bin',
            b'OTHER binary content',
            None,
            False,
            id='binary-header-regex',
        ),
        pytest.param(
            {
                'mainfile_name_re': r'.*\.nomad-test\.gz',
                'supported_compressions': ['gz'],
            },
            'example.nomad-test.gz',
            b'test content',
            'example.nomad-test.gz',
            b'test content',
            {'supported_compressions': []},
            True,
            id='compression',
        ),
    ],
)
def test_match_registered_parser(
    tmp_path,
    monkeypatch,
    parser_options,
    matching_name,
    matching_content,
    unmatching_name,
    unmatching_content,
    unmatching_options,
    compressed,
):
    parser = MatchingParser(name='generic', **parser_options)
    monkeypatch.setattr('nomad.parsing.parsers.parsers', [parser])

    matching_mainfile = tmp_path / matching_name
    unmatching_mainfile = tmp_path / unmatching_name
    if compressed:
        for path in {matching_mainfile, unmatching_mainfile}:
            with gzip.open(path, 'wb') as mainfile:
                mainfile.write(matching_content)
    else:
        matching_mainfile.write_bytes(matching_content)
        unmatching_mainfile.write_bytes(unmatching_content)

    matched_parser, mainfile_keys = match_parser(str(matching_mainfile))

    unmatching_parser = MatchingParser(
        name='generic-unmatching',
        **(unmatching_options or parser_options),
    )
    monkeypatch.setattr('nomad.parsing.parsers.parsers', [unmatching_parser])
    unmatched_parser, _ = match_parser(str(unmatching_mainfile))

    assert matched_parser is parser
    assert mainfile_keys is None
    assert unmatched_parser is None


def test_match_parser_returns_child_keys(tmp_path, monkeypatch):
    class ChildParser:
        def get_mainfile_keys(self, filename, decoded_buffer):
            return ['second', 'first']

    parser = MatchingParserInterface(
        'unused.parser.Class',
        name='children',
        mainfile_name_re=r'.*\.nomad-test',
    )
    monkeypatch.setattr(parser, 'import_parser_class', lambda: ChildParser)
    monkeypatch.setattr('nomad.parsing.parsers.parsers', [parser])

    mainfile = tmp_path / 'example.nomad-test'
    mainfile.write_text('test content')

    matched_parser, mainfile_keys = match_parser(str(mainfile))

    assert matched_parser is parser
    assert parser.creates_children
    assert mainfile_keys == ['first', 'second']


def test_match_parser_matching_order(tmp_path, monkeypatch):
    mainfile = tmp_path / 'mainfile.txt'
    mainfile.write_text('contents')
    parsers_to_match = [
        MatchingParser(name='unordered'),
        MatchingParser(name='ordered-later', matching_order=-1),
        MatchingParser(name='ordered-first', matching_order=-2),
    ]
    monkeypatch.setattr('nomad.parsing.parsers.parsers', parsers_to_match)

    parser, _ = match_parser(str(mainfile))

    assert parser.name == 'ordered-first'


def test_match_parser_sorts_equal_matching_orders_alphabetically(tmp_path, monkeypatch):
    mainfile = tmp_path / 'mainfile.txt'
    mainfile.write_text('contents')
    parsers_to_match = [
        MatchingParser(name='second-alphabetically', matching_order=-1),
        MatchingParser(name='first-alphabetically', matching_order=-1),
    ]
    monkeypatch.setattr('nomad.parsing.parsers.parsers', parsers_to_match)

    parser, _ = match_parser(str(mainfile))

    assert parser.name == 'first-alphabetically'


def test_match_parser_uses_registration_order_without_matching_order(
    tmp_path, monkeypatch
):
    mainfile = tmp_path / 'mainfile.txt'
    mainfile.write_text('contents')
    parsers_to_match = [
        MatchingParser(name='registered-first'),
        MatchingParser(name='registered-second'),
    ]
    monkeypatch.setattr('nomad.parsing.parsers.parsers', parsers_to_match)

    parser, _ = match_parser(str(mainfile))

    assert parser.name == 'registered-first'


def parser_in_dir(dir):
    for root, _, files in os.walk(dir):
        for file_name in files:
            file_path = os.path.join(root, file_name)

            if 'test' not in file_path:
                continue

            parser, mainfile_keys = match_parser(file_path)
            if parser is not None:
                try:
                    archives = run_parser(file_path, parser, mainfile_keys)

                    # check if the result can be dumped
                    for archive in archives:
                        dump_json(archive.m_to_dict())
                except Exception as e:
                    print(file_path, parser, 'FAILURE', e)
                    import traceback

                    traceback.print_exc()
                else:
                    print(file_path, parser, 'SUCCESS')


@pytest.fixture
def matching_parser():
    return MatchingParser(
        mainfile_mime_re=r'application/json|text/csv|application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        mainfile_name_re=r'.*\.(json|xlsx|csv)',
    )


@pytest.mark.parametrize(
    'mime, mocked_dict, file_content, expected_result',
    [
        pytest.param(
            'application/json',
            {'__has_all_keys': ['key1', 'key2']},
            {'key1': 'value1', 'key2': 'value2'},
            True,
            id='json_content_match',
        ),
        pytest.param(
            'application/json',
            {'__has_all_keys': ['key1', 'key2']},
            {'key1': 'value1', 'key3': 'value3'},
            False,
            id='json_content_no_match',
        ),
        pytest.param(
            'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            {'Sheet1': {'__has_all_keys': ['col1', 'col2']}, '__has_comment': '#'},
            {'Sheet1': {'col1': 'value1', 'col2': 'value2'}},
            True,
            id='excel_content_match',
        ),
        pytest.param(
            'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            {'Sheet1': {'__has_all_keys': ['col1', 'col2']}, '__has_comment': '#'},
            {'Sheet1': {'col1': 'value1', 'col3': 'value3'}},
            False,
            id='excel_content_no_match',
        ),
        pytest.param(
            'text/csv',
            {'__has_all_keys': ['col1', 'col2']},
            {'col1': ['value1'], 'col2': ['value2']},
            True,
            id='csv_content_match',
        ),
        pytest.param(
            'text/csv',
            {'__has_all_keys': ['col1', 'col2']},
            {'col1': ['value1'], 'col3': ['value3']},
            False,
            id='csv_content_no_match',
        ),
    ],
)
def test_is_mainfile_with_mocked_content(
    matching_parser, mime, mocked_dict, file_content, expected_result
):
    """Test is_mainfile with mocked content (JSON, Excel)."""
    import pandas as pd

    matching_parser._mainfile_contents_dict = mocked_dict

    with patch('builtins.open', new_callable=MagicMock) as mock_open:
        if mime.startswith('application/json'):
            with patch('json.load', return_value=file_content):
                result = matching_parser.is_mainfile(
                    filename='mocked_file.json',
                    mime=mime,
                    buffer=b'',
                    decoded_buffer='',
                )
                assert result == expected_result

        elif mime.startswith(
            'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        ):
            with patch(
                'nomad.parsing.tabular.read_table_data',
                return_value=(MagicMock(to_dict=lambda: file_content),),
            ):
                result = matching_parser.is_mainfile(
                    filename='mocked_file.xlsx',
                    mime=mime,
                    buffer=b'',
                    decoded_buffer='',
                )
                assert result == expected_result
        elif mime == 'text/csv':
            with patch(
                'pandas.read_csv',
                return_value=pd.DataFrame(file_content),
            ):
                result = matching_parser.is_mainfile(
                    filename='mocked_file.csv',
                    mime=mime,
                    buffer=b'',
                    decoded_buffer='',
                )
                assert result == expected_result


if __name__ == '__main__':
    import os
    import sys

    assert len(sys.argv) == 2 and os.path.isdir(sys.argv[1]), (
        'One argument with an directory path is required.'
    )

    parser_in_dir(sys.argv[1])
