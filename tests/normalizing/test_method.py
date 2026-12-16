# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

from types import SimpleNamespace
from typing import cast

import numpy as np
import pytest

from nomad.config import config
from nomad.datamodel import ArchiveSection, EntryArchive
from nomad.datamodel.results import (
    HubbardKanamoriModel,
    Material,
    Method,
    Results,
    Simulation,
)
from nomad.normalizing.method import (
    DFTMethod,
    DMFTMethod,
    ExcitedStateMethod,
    MethodNormalizer,
    TBMethod,
)
from nomad.normalizing.results import ResultsNormalizer
from nomad.units import ureg
from nomad.utils import RestrictedDict


class InputSection(SimpleNamespace):
    def __getitem__(self, name):
        return getattr(self, name)

    def m_path(self):
        return self.path

    def m_xpath(self, path):
        current = self
        for name in path.split('.'):
            current = getattr(current, name, None)
            if current is None:
                return None
        return current


class InputRun(InputSection):
    def m_xpath(self, path):
        if path == 'system[-1].atoms.lattice_vectors_reciprocal':
            return self.reciprocal_lattices
        if path.startswith('method[-1].'):
            try:
                method = self.method[-1]
            except IndexError:
                return None
            value = method
            for name in path.removeprefix('method[-1].').split('.'):
                value = getattr(value, name, None)
                if value is None:
                    return None
            return value
        return None


class InputArchive:
    def __init__(self, run=None):
        self.run = [run or InputRun(method=[], calculation=[])]
        self.metadata = InputSection(upload_id='synthetic-upload')
        self.workflow2 = InputSection(
            name='SinglePoint',
            m_def=InputSection(
                name='SinglePoint',
                qualified_name=lambda: 'synthetic.workflow',
            ),
        )
        self.results = InputSection(method=None, material=None, properties=None)

    def m_xpath(self, path):
        if path == 'run[0].program.name':
            return self.run[0].program.name
        return None


def make_dft_input_method(
    *,
    functional_names=('GGA_C_PBE', 'GGA_X_PBE'),
    path='method/0',
    k_mesh=None,
):
    components = {
        'exchange': [],
        'correlation': [],
        'hybrid': [],
        'contributions': [],
    }
    for name in functional_names:
        if name.startswith('HYB_'):
            group = 'hybrid'
        elif '_X_' in name:
            group = 'exchange'
        elif '_C_' in name:
            group = 'correlation'
        else:
            group = 'contributions'
        components[group].append(InputSection(name=name, weight=None))
    xc_functional = InputSection(**components, name=None)
    return InputSection(
        path=path,
        label=None,
        electronic=InputSection(
            method='DFT',
            smearing=InputSection(kind='gaussian', width=1e-20 * ureg.joule),
            n_spin_channels=2,
            van_der_waals_method='G06',
            relativity_method='scalar_relativistic',
        ),
        dft=InputSection(xc_functional=xc_functional),
        scf=InputSection(threshold_energy_change=1e-24 * ureg.joule),
        electrons_representation=[
            InputSection(
                scope=['wavefunction'],
                type='plane waves',
                native_tier=None,
                basis_set=[],
            )
        ],
        atom_parameters=[],
        core_method_ref=None,
        starting_method_ref=None,
        k_mesh=k_mesh,
    )


def make_method_archive(methods=None):
    k_mesh = InputSection(
        grid=[1, 1, 1],
        n_points=None,
        points=None,
        sampling_method='Gamma-centered',
        dimensionality=None,
    )
    run = InputRun(
        program=InputSection(name='VASP', version='6.0', version_internal=None),
        method=methods or [make_dft_input_method(k_mesh=k_mesh)],
        calculation=[],
        reciprocal_lattices=np.eye(3) * 2 * np.pi / 5.431,
    )
    return InputArchive(run)


def make_dft_method(repr_method=None):
    return DFTMethod(
        logger=None,
        entry_archive=make_method_archive(),
        methods=[],
        repr_method=repr_method,
        repr_system=None,
        method=Method(),
        method_name='DFT',
        settings_basis_set=RestrictedDict(
            mandatory_keys=[None], optional_keys=[None], forbidden_values=[None]
        ),
        functional_long_name='',
    )


@pytest.mark.parametrize(
    'scope, representation_type, basis_set_types, expected',
    [
        (['wavefunction'], 'plane waves', [], 'plane waves'),
        (['wavefunction'], 'real_space_grid', [], 'real-space grid'),
        (['wavefunction'], 'APW', [], '(L)APW+lo'),
        (['wavefunction'], 'gaussians + plane waves', [], 'plane waves'),
        (
            ['wavefunction'],
            'atom-centered orbitals',
            ['numeric AOs'],
            'numeric AOs',
        ),
        (
            ['wavefunction'],
            'support functions',
            ['psinc functions'],
            'psinc functions',
        ),
        (['density'], 'plane waves', [], None),
    ],
)
def test_basis_set_type(scope, representation_type, basis_set_types, expected):
    normalizer = make_dft_method()
    representation = InputSection(
        scope=scope,
        type=representation_type,
        basis_set=[InputSection(type=value) for value in basis_set_types],
    )
    repr_method = InputSection(electrons_representation=[representation])

    assert normalizer.basis_set_type(repr_method) == expected


def test_dft_method_from_synthetic_sections():
    archive = make_method_archive()
    material = Material(chemical_formula_hill='Si', structural_type='bulk')
    normalizer = MethodNormalizer(
        archive, repr_system=None, material=material, logger=None
    )

    result = normalizer.method()
    dft = result.simulation.dft
    input_k_mesh = archive.run[0].method[-1].k_mesh

    assert result.method_name == 'DFT'
    assert result.simulation.program_name == 'VASP'
    assert result.simulation.program_version == '6.0'
    assert dft.basis_set_type == 'plane waves'
    assert dft.core_electron_treatment == 'pseudopotential'
    assert dft.xc_functional_names == ['GGA_C_PBE', 'GGA_X_PBE']
    assert dft.xc_functional_type == 'GGA'
    assert dft.smearing_kind == 'gaussian'
    assert dft.smearing_width == pytest.approx(1e-20)
    assert dft.spin_polarized is True
    assert dft.scf_threshold_energy_change.to(ureg.joule).magnitude == pytest.approx(
        1e-24
    )
    assert dft.van_der_Waals_method == 'G06'
    assert dft.relativity_method == 'scalar_relativistic'
    assert result.simulation.precision.k_line_density.magnitude == pytest.approx(
        5.431 / (2 * np.pi)
    )
    assert input_k_mesh.n_points == 1
    assert input_k_mesh.dimensionality == 3
    assert np.array_equal(input_k_mesh.points, [[0, 0, 0]])


def test_method_normalizer_resolves_referenced_method():
    first = make_dft_input_method(
        functional_names=('GGA_C_PBE', 'GGA_X_PBE'), path='method/0'
    )
    second = make_dft_input_method(
        functional_names=('LDA_C_PW', 'LDA_X'), path='method/1'
    )
    second.starting_method_ref = first
    archive = make_method_archive([first, second])
    normalizer = MethodNormalizer(
        archive,
        repr_system=None,
        material=Material(chemical_formula_hill='Si', structural_type='bulk'),
        logger=None,
    )

    result = normalizer.method()

    assert result.method_name == 'DFT'
    assert result.simulation.dft.xc_functional_names == ['LDA_C_PW', 'LDA_X']
    assert result.simulation.dft.xc_functional_type == 'LDA'


def test_method_normalizer_resolves_core_method_reference():
    core_method = make_dft_input_method(
        functional_names=('GGA_C_PBE', 'GGA_X_PBE'), path='method/0'
    )
    referenced_method = make_dft_input_method(
        functional_names=('LDA_C_PW', 'LDA_X'), path='method/1'
    )
    referenced_method.core_method_ref = core_method
    archive = make_method_archive([core_method, referenced_method])
    normalizer = MethodNormalizer(
        archive,
        repr_system=None,
        material=Material(chemical_formula_hill='Si', structural_type='bulk'),
        logger=None,
    )

    result = normalizer.method()

    assert result.method_name == 'DFT'
    assert result.simulation.dft.xc_functional_names == ['GGA_C_PBE', 'GGA_X_PBE']


@pytest.mark.parametrize(
    'functional_names, expected',
    [
        ([], config.services.unavailable_value),
        (['FOO_X_FIGHTERS', 'BAR_C_EXAM'], config.services.unavailable_value),
        (['LDA_X', 'LDA_C_PW'], 'LDA'),
        (['GGA_C_PBE', 'GGA_X_PBE'], 'GGA'),
        (['MGGA_X_M06', 'MGGA_C_M06'], 'meta-GGA'),
        (['MGGA_C_M05', 'HYB_MGGA_X_M05'], 'hyper-GGA'),
        (['HYB_GGA_XC_B3LYP'], 'hybrid'),
    ],
)
def test_jacobs_ladder_value(functional_names, expected):
    assert make_dft_method().xc_functional_type(functional_names) == expected


@pytest.mark.parametrize(
    'functional_name, expected',
    [
        ('HYB_GGA_XC_B3LYP', 0.2),
        ('HYB_GGA_XC_PBEH', 0.25),
        ('HYB_MGGA_X_M05', 0.28),
        ('HYB_GGA_XC_PBE0_13', 1 / 3),
        ('HYB_GGA_XC_PBE38', 3 / 8),
        ('HYB_GGA_XC_PBE50', 0.5),
        ('HYB_MGGA_X_M06_2X', 0.54),
        ('HYB_MGGA_X_M05_2X', 0.56),
    ],
)
def test_exact_exchange_mixing_factor(functional_name, expected):
    xc_functional = InputSection(hybrid=[], name=None)
    repr_method = InputSection(dft=InputSection(xc_functional=xc_functional))

    assert (
        make_dft_method(repr_method).exact_exchange_mixing_factor([functional_name])
        == expected
    )


def test_exact_exchange_mixing_factor_prefers_explicit_value():
    hybrid = InputSection(parameters={'exact_exchange_mixing_factor': 0.3})
    repr_method = InputSection(
        dft=InputSection(xc_functional=InputSection(hybrid=[hybrid]))
    )

    assert (
        make_dft_method(repr_method).exact_exchange_mixing_factor(['HYB_GGA_XC_B3LYP'])
        == 0.3
    )


def test_hubbard_kanamori_model():
    input_hubbard = HubbardKanamoriModel(
        orbital='3d',
        double_counting_correction='Dudarev',
        u=4.5e-19 * ureg.joule,
        j=1e-19 * ureg.joule,
    )
    method = InputSection(
        atom_parameters=[InputSection(label='Ti', hubbard_kanamori_model=input_hubbard)]
    )

    result = make_dft_method().hubbard_kanamori_model([method])

    assert len(result) == 1
    assert result[0].atom_label == 'Ti'
    assert result[0].orbital == '3d'
    assert result[0].u.to(ureg.joule).magnitude == pytest.approx(4.5e-19)
    assert result[0].j.to(ureg.joule).magnitude == pytest.approx(1e-19)
    assert result[0].u_effective.to(ureg.joule).magnitude == pytest.approx(3.5e-19)
    assert result[0].double_counting_correction == 'Dudarev'


def test_tb_wannier_method():
    method = Method()
    result = TBMethod(
        logger=None,
        repr_method=cast(
            ArchiveSection,
            InputSection(
                tb=InputSection(
                    name='Wannier',
                    wannier=InputSection(is_maximally_localized=False),
                )
            ),
        ),
        method=method,
        method_name='TB',
    ).simulation()

    assert method.method_name == 'TB'
    assert result.tb.type == 'Wannier'
    assert result.tb.localization_type == 'single_shot'


@pytest.mark.parametrize(
    'method_name, details, expected_type, expected_solver',
    [
        ('GW', {'type': 'G0W0'}, 'G0W0', None),
        (
            'BSE',
            {'type': 'Singlet', 'solver': 'Lanczos-Haydock'},
            'Singlet',
            'Lanczos-Haydock',
        ),
    ],
)
def test_excited_state_method(method_name, details, expected_type, expected_solver):
    method = Method()
    repr_method = InputSection(**{method_name.lower(): InputSection(**details)})
    assert Simulation.m_def is not None
    method_def = {
        value.sub_section.name: value
        for value in Simulation.m_def.all_sub_sections.values()
    }

    simulation = ExcitedStateMethod(
        logger=None,
        repr_method=cast(ArchiveSection, repr_method),
        method=method,
        method_def=method_def,
        method_name=method_name,
    ).simulation()

    section = getattr(simulation, method_name.lower())
    assert method.method_name == method_name
    assert section.type == expected_type
    if expected_solver:
        assert section.solver == expected_solver


def test_dmft_method():
    lattice_model = InputSection(
        hubbard_kanamori_model=[
            InputSection(u=4e-19 * ureg.joule, jh=0.6e-19 * ureg.joule)
        ]
    )
    repr_method = InputSection(
        dmft=InputSection(
            impurity_solver='CT-HYB',
            inverse_temperature=60.0,
            magnetic_state='paramagnetic',
        ),
        starting_method_ref=InputSection(lattice_model_hamiltonian=[lattice_model]),
    )
    method = Method()

    simulation = DMFTMethod(
        logger=None,
        repr_method=cast(ArchiveSection, repr_method),
        method=method,
        method_name='DMFT',
    ).simulation()

    assert method.method_name == 'DMFT'
    assert simulation.dmft.impurity_solver_type == 'CT-HYB'
    assert simulation.dmft.inverse_temperature.magnitude == 60.0
    assert simulation.dmft.magnetic_state == 'paramagnetic'
    assert simulation.dmft.u.to(ureg.joule).magnitude == pytest.approx(4e-19)
    assert simulation.dmft.jh.to(ureg.joule).magnitude == pytest.approx(0.6e-19)


def test_method_from_measurement():
    archive = EntryArchive(results=Results())
    normalizer = ResultsNormalizer()
    normalizer.entry_archive = archive

    normalizer.normalize_measurement(
        InputSection(method_abbreviation='EELS', sample=[], m_xpath=lambda _: None)
    )

    assert archive.results.method.method_name == 'EELS'
