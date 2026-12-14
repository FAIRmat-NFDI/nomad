# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""
The byte-level format of the archives NOMAD writes.

The digests pin the on-disk format of `write_archive` and `combine_archive` under the
default archive settings. They were produced with msglc 260825, the library NOMAD used
before `nomad_ext.archive`. Archives already stored by NOMAD deployments have exactly this
format, so a change of any digest is a format change: never update them to make a test
pass.
"""

import hashlib
import io
import random
from pathlib import Path
from types import SimpleNamespace

import pytest
from nomad_ext.archive import ARCHIVE_MAGIC, LEGACY_ARCHIVE_MAGIC

from nomad.archive.utils import combine_archive, read_archive, to_json, write_archive
from nomad.config import config
from nomad.config.models.config import Archive
from nomad.datamodel import EntryArchive, EntryMetadata
from nomad.datamodel.results import Material, Results

GOLDEN_DIGESTS = {
    'entry_path': '79eb14f31745a725c52e8c69888f4a11812997cb2a7ae762a541f5c3aba02e4f',
    'entry_file': '79eb14f31745a725c52e8c69888f4a11812997cb2a7ae762a541f5c3aba02e4f',
    'large_entry_path': '3bb1da2bbd4299fdb1b150ea1cf9507e2db9431987d597e36dc006157ebac6dc',
    'combined': '44bd87493bcb6b3b6f09e0765f2f18d8287f49b8bde3dabb7a1f1e0a9a2fad7f',
}


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _entry(seed: int, array_len: int) -> dict:
    """
    Return a deterministic dict shaped like an entry archive.

    The values must be identical on every platform. Only `random()`, `uniform()`,
    `randint()` and `choices()` are used: `gauss()` and the other distributions call
    `math.log`/`math.cos`, whose last bit differs between C math libraries.
    """
    rng = random.Random(seed)

    def token(k: int = 10) -> str:
        return ''.join(rng.choices('abcdefghijklmnopqrstuvwxyzäö_', k=k))

    return {
        'metadata': {
            'entry_id': token(28),
            'mainfile': f'{token()}/vasprun.xml',
            'n_quantities': rng.randint(0, 2**40),
            'published': True,
            'quantities': [f'run.calculation.{token()}' for _ in range(100)],
        },
        'results': {
            'material': {'elements': ['Si', 'O'], 'chemical_formula_hill': 'O2Si'},
            'properties': {
                'dos': {
                    'energies': [rng.uniform(-20, 20) for _ in range(array_len)],
                    'values': [rng.random() for _ in range(array_len)],
                }
            },
        },
        'run': [
            {
                'calculation': [
                    {
                        'energy': rng.uniform(-1e-17, 0),
                        'forces': [
                            [rng.uniform(-1e-9, 1e-9) for _ in range(3)]
                            for _ in range(9)
                        ],
                        'scf_iteration': [
                            {'energy': rng.random()} for _ in range(rng.randint(5, 30))
                        ],
                    }
                    for _ in range(20)
                ]
            }
        ],
        'processing_logs': [{'event': token(40), 'level': 'INFO'} for _ in range(10)],
    }


@pytest.fixture(autouse=True)
def default_archive_config():
    """Use the default archive settings, also after tests that change them."""
    config.archive.initialize(tmp_dir=config.fs.tmp)
    yield
    config.archive.initialize(tmp_dir=config.fs.tmp)


def write_outputs(tmp_path: Path) -> dict[str, bytes]:
    """Write the golden archives with NOMAD's functions and return their bytes."""
    outputs: dict[str, bytes] = {}
    entries = {f'entry_{i}': _entry(seed=i, array_len=2000) for i in range(3)}

    path = tmp_path / 'entry.msg'
    write_archive(str(path), {'entry_0': entries['entry_0']})
    outputs['entry_path'] = path.read_bytes()

    file = io.BytesIO()
    write_archive(file, {'entry_0': entries['entry_0']})
    outputs['entry_file'] = file.getvalue()

    # more than the 4 MiB small object threshold: blocked lists
    path = tmp_path / 'large.msg'
    write_archive(str(path), {'large': _entry(seed=100, array_len=300_000)})
    outputs['large_entry_path'] = path.read_bytes()

    # packing an upload: re-reads the staged archives and combines them
    staged = []
    for entry_id, data in entries.items():
        entry_path = tmp_path / f'{entry_id}.msg'
        write_archive(str(entry_path), {entry_id: data})
        staged.append((entry_id, SimpleNamespace(os_path=str(entry_path))))
    staged.append(('entry_without_archive', None))
    combined = tmp_path / 'combined.msg'
    combine_archive(str(combined), staged)
    outputs['combined'] = combined.read_bytes()
    return outputs


def test_archives_match_golden_digests(tmp_path):
    outputs = write_outputs(tmp_path)
    assert {name: _sha256(data) for name, data in outputs.items()} == GOLDEN_DIGESTS


def test_new_magic_only_changes_the_magic(tmp_path):
    Archive(write_legacy_magic=False).initialize(tmp_dir=config.fs.tmp)
    outputs = write_outputs(tmp_path)
    for name, data in outputs.items():
        assert data.startswith(ARCHIVE_MAGIC)
        legacy = data.replace(ARCHIVE_MAGIC, LEGACY_ARCHIVE_MAGIC)
        assert _sha256(legacy) == GOLDEN_DIGESTS[name], name


def test_golden_archives_round_trip(tmp_path):
    write_outputs(tmp_path)
    with read_archive(str(tmp_path / 'combined.msg')) as reader:
        assert to_json(reader['entry_1']) == _entry(seed=1, array_len=2000)
        assert to_json(reader['entry_without_archive']) == {}
    with read_archive(str(tmp_path / 'large.msg')) as reader:
        dos = reader['large']['results']['properties']['dos']
        assert (
            to_json(dos['energies'][299_999])
            == _entry(seed=100, array_len=300_000)['results']['properties']['dos'][
                'energies'
            ][299_999]
        )


def test_streamed_archive_matches_dict(tmp_path):
    """`Entry.write_archive` streams `m_to_dict`; the bytes must equal the dict's."""
    archive = EntryArchive(
        metadata=EntryMetadata(entry_id='test_entry', mainfile='a/b/vasprun.xml'),
        results=Results(material=Material(elements=['Si', 'O'])),
    )
    streamed, plain = tmp_path / 'streamed.msg', tmp_path / 'plain.msg'
    write_archive(
        str(streamed), {'test_entry': archive.m_to_dict(return_as_generator=True)}
    )
    write_archive(str(plain), {'test_entry': archive.m_to_dict()})
    assert streamed.read_bytes() == plain.read_bytes()
