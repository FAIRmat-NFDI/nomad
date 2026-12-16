# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

from types import SimpleNamespace
from unittest.mock import Mock

import numpy as np
import pytest

from nomad.datamodel import EntryArchive
from nomad.datamodel.metainfo.measurements import (
    EELSMeasurement,
    Measurement,
    Sample,
    Spectrum,
)
from nomad.datamodel.metainfo.measurements import Instrument as MeasurementInstrument
from nomad.datamodel.results import EELSInstrument
from nomad.metainfo import Section, SubSection
from nomad.normalizing import results as results_module
from nomad.normalizing.results import ResultsNormalizer
from nomad.units import ureg


def generic_workflow(name, results, method=None):
    return SimpleNamespace(
        m_def=SimpleNamespace(name=name, qualified_name=lambda: f'test.{name}'),
        results=results,
        method=method,
    )


@pytest.mark.parametrize(
    'resolver, section',
    [
        pytest.param(
            'resolve_band_structure',
            SimpleNamespace(segment=[]),
            id='band structure without segments',
        ),
        pytest.param(
            'resolve_band_structure',
            SimpleNamespace(
                segment=[
                    SimpleNamespace(
                        energies=np.empty((1, 0, 2)),
                        kpoints=np.empty((0, 3)),
                    )
                ]
            ),
            id='band structure without data',
        ),
        pytest.param(
            'resolve_dos',
            SimpleNamespace(energies=np.array([]), total=[]),
            id='DOS without energies or values',
        ),
        pytest.param(
            'resolve_dos',
            SimpleNamespace(energies=np.array([0.0]), total=[]),
            id='DOS without values',
        ),
    ],
)
def test_property_resolvers_skip_incomplete_data(monkeypatch, resolver, section):
    normalizer = ResultsNormalizer()
    normalizer.entry_archive = EntryArchive()
    if resolver == 'resolve_band_structure':
        monkeypatch.setattr(results_module, 'traverse_reversed', lambda *_: [section])
    else:
        monkeypatch.setattr(
            results_module, 'extract_section', lambda *_, **__: [section]
        )

    assert getattr(normalizer, resolver)() == []


def test_band_structure_resolver_with_generic_data(monkeypatch):
    source = SimpleNamespace(
        segment=[
            SimpleNamespace(
                energies=np.ones((2, 100, 2)),
                kpoints=np.ones((100, 3)),
            )
        ],
        band_gap=[],
        energy_fermi=0.25,
    )

    class NormalizedBandStructure:
        pass

    monkeypatch.setattr(results_module, 'traverse_reversed', lambda *_: [source])
    monkeypatch.setattr(
        results_module, 'BandStructureElectronic', NormalizedBandStructure
    )
    normalizer = ResultsNormalizer()
    normalizer.entry_archive = EntryArchive()

    result = normalizer.resolve_band_structure()[0]

    assert result.reciprocal_cell is source
    assert result.segment is source.segment
    assert result.spin_polarized is True
    assert result.energy_fermi == source.energy_fermi


@pytest.mark.parametrize(
    'spin_channels, spin_polarized',
    [
        pytest.param([0], False, id='unpolarized'),
        pytest.param([0, 1], True, id='polarized'),
    ],
)
def test_dos_resolver_with_generic_data(monkeypatch, spin_channels, spin_polarized):
    sources = [
        SimpleNamespace(
            energies=np.array([0.0, 1.0]),
            total=[SimpleNamespace(value=SimpleNamespace(magnitude=np.array([1, 2])))],
            energy_fermi=0.5,
            energy_ref=0.0,
            band_gap=[],
            spin_channel=spin_channel,
            m_def=SimpleNamespace(all_sub_sections={}),
        )
        for spin_channel in spin_channels
    ]

    class NormalizedDOS:
        def __init__(self):
            self.data = []

        def m_create(self, _):
            data = SimpleNamespace(m_def=SimpleNamespace(all_quantities={}))
            self.data.append(data)
            return data

    monkeypatch.setattr(
        results_module,
        'extract_section',
        lambda *_, **__: sources,
    )
    monkeypatch.setattr(results_module, 'DOSElectronicNew', NormalizedDOS)
    normalizer = ResultsNormalizer()
    normalizer.entry_archive = EntryArchive()

    result = normalizer.resolve_dos()[0]

    assert result.spin_polarized is spin_polarized
    assert [data.spin_channel for data in result.data] == spin_channels
    assert all(data.energies is source for data, source in zip(result.data, sources))


def test_eels_measurement_normalization():
    class InstrumentWithEELS(MeasurementInstrument):
        m_def = Section()
        eels = SubSection(sub_section=EELSInstrument.m_def)

    class MeasurementWithEELS(Measurement):
        m_def = Section()
        eels = SubSection(sub_section=EELSMeasurement.m_def)

    archive = EntryArchive()
    measurement = MeasurementWithEELS(method_abbreviation='EELS')
    measurement.sample.append(Sample(elements=['Si', 'O'], chemical_formula='SiO'))
    measurement.eels = EELSMeasurement(
        spectrum=Spectrum(
            count=np.array([1.0, 2.0, 3.0]),
            energy=np.array([100.0, 150.0, 200.0]) * ureg.eV,
        )
    )
    instrument = InstrumentWithEELS()
    instrument.eels = EELSInstrument(
        min_energy=100 * ureg.eV,
        max_energy=200 * ureg.eV,
        detector_type='Generic detector',
        resolution=1 * ureg.eV,
    )
    measurement.instrument.append(instrument)
    archive.measurement.append(measurement)

    ResultsNormalizer().normalize(archive)

    assert archive.results.method.method_name == 'EELS'
    assert archive.results.material.chemical_formula_descriptive == 'SiO'
    assert set(archive.results.material.elements) == {'Si', 'O'}
    spectra = archive.results.properties.spectroscopic.spectra
    assert len(spectra) == 1
    assert spectra[0].type == 'EELS'
    assert spectra[0].label == 'experiment'
    assert spectra[0].n_energies == 3
    assert spectra[0].energies.to('eV').magnitude.tolist() == [100.0, 150.0, 200.0]
    assert spectra[0].intensities.tolist() == [1.0, 2.0, 3.0]
    assert spectra[0].provenance.label == 'EELSDB'
    assert spectra[0].provenance.eels.detector_type == 'Generic detector'
    assert spectra[0].provenance.eels.resolution.to('eV').magnitude == 1.0


@pytest.mark.parametrize(
    'workflow_name, results, resolver, expected',
    [
        pytest.param(
            'EquationOfState',
            SimpleNamespace(
                eos_fit=[SimpleNamespace(bulk_modulus=10000, function_name='murnaghan')]
            ),
            'bulk_modulus',
            [('murnaghan', 10000)],
            id='equation-of-state bulk modulus',
        ),
        pytest.param(
            'Elastic',
            SimpleNamespace(
                bulk_modulus_hill=10000,
                bulk_modulus_voigt=10000,
                bulk_modulus_reuss=10000,
            ),
            'bulk_modulus',
            [
                ('voigt_reuss_hill_average', 10000),
                ('voigt_average', 10000),
                ('reuss_average', 10000),
            ],
            id='elastic bulk moduli',
        ),
        pytest.param(
            'Elastic',
            SimpleNamespace(
                shear_modulus_hill=10000,
                shear_modulus_voigt=10000,
                shear_modulus_reuss=10000,
            ),
            'shear_modulus',
            [
                ('voigt_reuss_hill_average', 10000),
                ('voigt_average', 10000),
                ('reuss_average', 10000),
            ],
            id='elastic shear moduli',
        ),
    ],
)
def test_mechanical_resolvers_with_generic_workflow(
    workflow_name, results, resolver, expected
):
    normalizer = ResultsNormalizer()
    normalizer.entry_archive = Mock(
        spec=EntryArchive, workflow2=generic_workflow(workflow_name, results)
    )

    normalized = getattr(normalizer, resolver)()

    assert [(value.type, value.value.magnitude) for value in normalized] == expected


def test_energy_volume_curves_with_generic_workflow(monkeypatch):
    fit = SimpleNamespace(
        fitted_energies=np.array([1.0, 2.0]),
        function_name='murnaghan',
    )
    results = SimpleNamespace(
        volumes=np.array([10.0, 20.0]),
        energies=np.array([1.0, 2.0]),
        eos_fit=[fit],
    )
    monkeypatch.setattr(
        results_module,
        'EnergyVolumeCurve',
        SimpleNamespace,
    )
    normalizer = ResultsNormalizer()
    normalizer.entry_archive = Mock(
        spec=EntryArchive, workflow2=generic_workflow('EquationOfState', results)
    )

    curves = normalizer.energy_volume_curves()

    assert [curve.type for curve in curves] == ['raw', 'murnaghan']
    assert curves[0].volumes is results
    assert curves[0].energies_raw is results
    assert curves[1].energies_fit is fit


@pytest.mark.parametrize(
    'resolver, result_model, expected_attributes',
    [
        pytest.param(
            'resolve_magnetic_shielding',
            'MagneticShielding',
            {'value': 'value'},
            id='magnetic shielding',
        ),
        pytest.param(
            'resolve_spin_spin_coupling',
            'SpinSpinCoupling',
            {'source': 'simulation', 'contribution': 'total', 'value': 'value'},
            id='spin-spin coupling',
        ),
        pytest.param(
            'resolve_magnetic_susceptibility',
            'MagneticSusceptibility',
            {
                'source': 'simulation',
                'scale_dimension': 'macroscopic',
                'value': 'value',
            },
            id='magnetic susceptibility',
        ),
    ],
)
def test_magnetic_resolvers_with_generic_data(
    monkeypatch, resolver, result_model, expected_attributes
):
    source = SimpleNamespace(
        value=np.ones((3, 3)),
        reduced_value=None,
        contribution='total',
        scale_dimension='macroscopic',
    )
    monkeypatch.setattr(results_module, 'traverse_reversed', lambda *_: [source])
    monkeypatch.setattr(
        results_module,
        result_model,
        SimpleNamespace,
    )
    normalizer = ResultsNormalizer()
    normalizer.entry_archive = EntryArchive()

    normalized = getattr(normalizer, resolver)(['run', 'calculation', 'property'])

    assert len(normalized) == 1
    for attribute, expected in expected_attributes.items():
        actual = getattr(normalized[0], attribute)
        if expected == 'value':
            assert actual is source
        else:
            assert actual == expected


@pytest.mark.parametrize(
    'resolver, result_model, source',
    [
        pytest.param(
            'band_structure_phonon',
            'BandStructurePhonon',
            SimpleNamespace(
                segment=[
                    SimpleNamespace(
                        energies=np.ones((1, 100, 2)),
                        kpoints=np.ones((100, 3)),
                    )
                ]
            ),
            id='phonon band structure',
        ),
        pytest.param(
            'dos_phonon',
            'DOSPhonon',
            SimpleNamespace(
                energies=np.array([0.0, 1.0]),
                total=[
                    SimpleNamespace(value=SimpleNamespace(magnitude=np.array([1, 2])))
                ],
            ),
            id='phonon DOS',
        ),
    ],
)
def test_phonon_resolvers_with_generic_data(
    monkeypatch, resolver, result_model, source
):
    class NormalizedProperty:
        pass

    monkeypatch.setattr(results_module, 'traverse_reversed', lambda *_: [source])
    monkeypatch.setattr(results_module, result_model, NormalizedProperty)
    normalizer = ResultsNormalizer()
    normalizer.entry_archive = EntryArchive()

    result = getattr(normalizer, resolver)()

    if resolver == 'band_structure_phonon':
        assert result.segment is source.segment
    else:
        assert result.energies is source
        assert result.total is source.total


@pytest.mark.parametrize(
    'resolver, source_attribute, output_attribute',
    [
        pytest.param(
            'energy_free_helmholtz',
            'vibrational_free_energy_at_constant_volume',
            'energies',
            id='Helmholtz free energy',
        ),
        pytest.param(
            'heat_capacity_constant_volume',
            'heat_capacity_c_v',
            'heat_capacities',
            id='heat capacity',
        ),
    ],
)
def test_thermodynamic_resolvers_with_generic_workflow_data(
    monkeypatch, resolver, source_attribute, output_attribute
):
    source = SimpleNamespace(
        temperature=np.array([300.0, 400.0]),
        **{source_attribute: np.array([1.0, 2.0])},
    )
    workflow = SimpleNamespace(results=source)
    output_model = (
        'EnergyFreeHelmholtz'
        if resolver == 'energy_free_helmholtz'
        else 'HeatCapacityConstantVolume'
    )
    monkeypatch.setattr(results_module, 'traverse_reversed', lambda *_: [source])
    monkeypatch.setattr(results_module, output_model, SimpleNamespace)
    normalizer = ResultsNormalizer()
    normalizer.entry_archive = Mock(spec=EntryArchive, workflow2=workflow)

    result = getattr(normalizer, resolver)()

    assert getattr(result, output_attribute) is source
    assert result.temperatures is source


def test_geometry_optimization_resolver_with_generic_workflow(monkeypatch):
    results = SimpleNamespace(
        calculations_ref=['step'],
        calculation_result_ref=SimpleNamespace(system_ref='optimized system'),
        final_energy_difference=1.0,
        final_force_maximum=2.0,
        final_displacement_maximum=3.0,
    )
    workflow = SimpleNamespace(
        m_def=SimpleNamespace(
            name='GeometryOptimization', qualified_name=lambda: 'test'
        ),
        results=results,
        method=SimpleNamespace(
            type='atomic',
            convergence_tolerance_energy_difference=0.1,
            convergence_tolerance_force_maximum=0.2,
        ),
    )
    monkeypatch.setattr(results_module, 'traverse_reversed', lambda *_: [workflow])
    monkeypatch.setattr(results_module, 'GeometryOptimization', SimpleNamespace)
    normalizer = ResultsNormalizer()
    normalizer.entry_archive = EntryArchive()

    result = normalizer.geometry_optimization()

    assert result is not None
    assert result.trajectory == ['step']
    assert result.system_optimized == 'optimized system'
    assert result.final_energy_difference == 1.0
    assert result.type == 'atomic'


def test_trajectory_resolver_with_generic_workflow_data(monkeypatch):
    calculation = SimpleNamespace(
        time=0.5 * ureg.fs,
        volume=10 * ureg.angstrom**3,
        pressure=1 * ureg.pascal,
        temperature=300 * ureg.kelvin,
        energy=SimpleNamespace(
            potential=SimpleNamespace(value=-1 * ureg.eV),
        ),
    )
    workflow = SimpleNamespace(
        m_def=SimpleNamespace(name='MolecularDynamics', qualified_name=lambda: 'test'),
        method=SimpleNamespace(
            integration_timestep=0.5 * ureg.fs,
            thermodynamic_ensemble='NVT',
        ),
        results=SimpleNamespace(calculations_ref=[calculation]),
    )
    monkeypatch.setattr(results_module, 'traverse_reversed', lambda *_: [workflow])
    normalizer = ResultsNormalizer()
    normalizer.entry_archive = EntryArchive()

    trajectory = normalizer.trajectory()[0]

    assert trajectory.provenance.molecular_dynamics.ensemble_type == 'NVT'
    assert trajectory.volume.value.size == trajectory.volume.time.size == 1
    assert trajectory.pressure.value.size == trajectory.pressure.time.size == 1
    assert trajectory.temperature.value.size == trajectory.temperature.time.size == 1
    assert trajectory.energy_potential.value.size == 1


def test_rdf_resolver_with_generic_workflow_data(monkeypatch):
    workflow = generic_workflow(
        'MolecularDynamics',
        SimpleNamespace(),
        method=SimpleNamespace(
            integration_timestep=0.5 * ureg.fs,
            thermodynamic_ensemble='NVT',
        ),
    )
    rdf_values = SimpleNamespace(
        bins=np.array([0.0, 1e-10, 2e-10]) * ureg.meter,
        n_bins=3,
        value=np.array([0.0, 1.0, 2.0]),
        label='MOL-MOL',
        frame_start=0,
        frame_end=100,
    )
    rdf_workflow = SimpleNamespace(
        type='molecular',
        radial_distribution_function_values=[rdf_values],
        m_parent=SimpleNamespace(m_parent=SimpleNamespace(m_parent=workflow)),
    )
    monkeypatch.setattr(results_module, 'traverse_reversed', lambda *_: [rdf_workflow])
    normalizer = ResultsNormalizer()
    normalizer.entry_archive = Mock(spec=EntryArchive, workflow2=workflow)

    rdf = normalizer.rdf()[0]

    assert rdf.type == 'molecular'
    assert rdf.label == 'MOL-MOL'
    assert rdf.bins.to(ureg.meter).magnitude == pytest.approx(
        np.array([0.0, 1e-10, 2e-10])
    )
    assert rdf.value.tolist() == [0.0, 1.0, 2.0]
    assert rdf.n_bins == 3
    assert rdf.frame_start == 0
    assert rdf.frame_end == 100


def test_radius_of_gyration_resolver_with_generic_workflow_data(monkeypatch):
    value = SimpleNamespace(
        label='MOL',
        atomsgroup_ref=None,
        value=1.5e-10 * ureg.meter,
    )
    calculation = SimpleNamespace(
        system_ref='system',
        radius_of_gyration=[
            SimpleNamespace(
                kind='molecular',
                radius_of_gyration_values=[value],
            )
        ],
        time=0.5e-15 * ureg.second,
    )
    workflow = generic_workflow(
        'MolecularDynamics',
        SimpleNamespace(calculations_ref=[calculation]),
        method=SimpleNamespace(
            integration_timestep=0.5e-15 * ureg.second,
            thermodynamic_ensemble='NVT',
        ),
    )
    monkeypatch.setattr(results_module, 'traverse_reversed', lambda *_: [workflow])
    monkeypatch.setattr(results_module, 'RadiusOfGyration', SimpleNamespace)
    normalizer = ResultsNormalizer()
    normalizer.entry_archive = Mock(spec=EntryArchive, workflow2=workflow)

    rg = normalizer.rg()[0]

    assert rg.kind == 'molecular'
    assert rg.label == 'MOL'
    assert rg.value == [pytest.approx(1.5e-10)]
    assert rg.time == [pytest.approx(0.5e-15)]


def test_msd_resolver_with_generic_workflow_data(monkeypatch):
    value = SimpleNamespace(
        times=np.array([0.0, 1.0, 2.0]) * ureg.second,
        n_times=3,
        value=np.array([0.0, 1.0, 2.0]) * ureg.meter**2,
        label='MOL',
        errors=np.array([0.0, 1.0, 2.0]),
        diffusion_constant=SimpleNamespace(
            value=2.1 * ureg.meter**2 / ureg.second,
            error_type='Pearson correlation coefficient',
            errors=[0.98],
        ),
    )
    workflow = generic_workflow(
        'MolecularDynamics',
        SimpleNamespace(),
        method=SimpleNamespace(
            integration_timestep=0.5 * ureg.fs,
            thermodynamic_ensemble='NVT',
        ),
    )
    msd_workflow = SimpleNamespace(
        type='molecular',
        direction='xyz',
        error_type='bootstrapping',
        mean_squared_displacement_values=[value],
        m_parent=SimpleNamespace(m_parent=SimpleNamespace(m_parent=workflow)),
    )
    monkeypatch.setattr(results_module, 'traverse_reversed', lambda *_: [msd_workflow])
    normalizer = ResultsNormalizer()
    normalizer.entry_archive = Mock(spec=EntryArchive, workflow2=workflow)

    msd = normalizer.msd()[0]

    assert msd.type == 'molecular'
    assert msd.direction == 'xyz'
    assert msd.error_type == 'bootstrapping'
    assert msd.label == 'MOL'
    assert msd.times.to(ureg.second).magnitude.tolist() == [0.0, 1.0, 2.0]
    assert msd.value.to(ureg.meter**2).magnitude.tolist() == [0.0, 1.0, 2.0]
    assert msd.errors.tolist() == [0.0, 1.0, 2.0]
    assert msd.diffusion_constant_value.to(
        ureg.meter**2 / ureg.second
    ).magnitude == pytest.approx(2.1)
    assert msd.diffusion_constant_error_type == 'Pearson correlation coefficient'
    assert msd.diffusion_constant_errors == [0.98]


def test_properties_counts_calculations_without_schema_plugins(monkeypatch):
    monkeypatch.setattr(results_module, 'traverse_reversed', lambda *_: [])
    monkeypatch.setattr(results_module, 'extract_section', lambda *_, **__: [])
    normalizer = ResultsNormalizer()
    normalizer.entry_archive = EntryArchive()
    normalizer.section_run = SimpleNamespace(calculation=[None, None])

    properties, _, _, _ = normalizer.properties(None, None)

    assert properties.n_calculations == 2
