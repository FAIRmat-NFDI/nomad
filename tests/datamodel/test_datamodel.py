# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

import pytest

from nomad.datamodel.metainfo import SCHEMA_IMPORT_ERROR, runschema


@pytest.mark.skipif(runschema is None, reason=SCHEMA_IMPORT_ERROR)
def test_common_metainfo():
    from runschema.run import Run
    from runschema.system import Atoms, System

    run = Run()
    system = run.m_create(System)
    system.atoms = Atoms(labels=['H', 'H', 'O'])

    assert run.system[0].atoms.labels == ['H', 'H', 'O']


@pytest.mark.skipif(runschema is None, reason=SCHEMA_IMPORT_ERROR)
def test_vasp_metainfo():
    from electronicparsers.vasp.metainfo import vasp  # noqa: F401
    from runschema.run import Run

    run = Run()
    assert 'vasp_src_date' in run.m_def.all_quantities
