# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from nomad.datamodel import ArchiveSection
from nomad.datamodel.results import Material, Method
from nomad.normalizing.method import DFTMethod, MethodNormalizer
from nomad.units import ureg
from nomad.utils import RestrictedDict


def make_archive(upload_id='synthetic-upload'):
    run = SimpleNamespace(
        program=SimpleNamespace(name='exciting', version='1.0'),
        calculation=[],
    )
    return SimpleNamespace(
        run=[run],
        metadata=SimpleNamespace(upload_id=upload_id),
    )


def test_dft_method_ids_from_synthetic_inputs():
    archive = make_archive()
    repr_method = Mock(
        spec=ArchiveSection,
        electronic=SimpleNamespace(smearing=None),
        scf=SimpleNamespace(threshold_energy_change=1e-24 * ureg.joule),
    )
    normalizer = DFTMethod(
        logger=None,
        entry_archive=archive,
        methods=[],
        repr_method=repr_method,
        repr_system=None,
        method=Method(),
        method_name='DFT',
        functional_long_name='GGA_C_PBE+GGA_X_PBE',
    )
    settings = RestrictedDict(
        mandatory_keys=['basis_set_type'],
        optional_keys=[],
        forbidden_values=[None],
    )
    settings['basis_set_type'] = 'APW+lo'

    method_id = normalizer.method_id_dft(settings, normalizer._functional_long_name)
    parameter_id = normalizer.parameter_variation_id_dft(
        settings, normalizer._functional_long_name
    )

    assert method_id
    assert parameter_id
    assert (
        normalizer.method_id_dft(settings, normalizer._functional_long_name)
        == method_id
    )
    assert normalizer.method_id_dft(None, normalizer._functional_long_name) is None


def test_equation_of_state_id_uses_upload_method_and_material():
    archive = make_archive()
    normalizer = MethodNormalizer(
        archive,
        repr_system=None,
        material=Material(chemical_formula_hill='Si'),
        logger=None,
    )

    eos_id = normalizer.equation_of_state_id('method-id', 'ignored-formula')

    assert eos_id
    assert eos_id == normalizer.equation_of_state_id(
        'method-id', 'different-ignored-formula'
    )
    assert eos_id != MethodNormalizer(
        make_archive('another-upload'),
        repr_system=None,
        material=Material(chemical_formula_hill='Si'),
        logger=None,
    ).equation_of_state_id('method-id', 'Si')
    assert eos_id != normalizer.equation_of_state_id('other-method', 'Si')
    assert eos_id != MethodNormalizer(
        archive,
        repr_system=None,
        material=Material(chemical_formula_hill='C'),
        logger=None,
    ).equation_of_state_id('method-id', 'C')


@pytest.mark.parametrize(
    'upload_id, method_id, formula',
    [
        (None, 'method-id', 'Si'),
        ('upload-id', None, 'Si'),
        ('upload-id', 'method-id', None),
    ],
)
def test_equation_of_state_id_requires_complete_identity(upload_id, method_id, formula):
    normalizer = MethodNormalizer(
        make_archive(upload_id),
        repr_system=None,
        material=Material(chemical_formula_hill=formula),
        logger=None,
    )

    assert normalizer.equation_of_state_id(method_id, formula) is None
