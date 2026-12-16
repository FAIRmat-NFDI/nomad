# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

from types import SimpleNamespace

import pytest
from ase import Atoms
from matid.classification.classifications import (
    Atom,
    Class0D,
    Class1D,
    Class2D,
    Class3D,
    Material2D,
    Surface,
)

from nomad.datamodel import EntryArchive
from nomad.datamodel.results import Material, Results, WyckoffSet
from nomad.normalizing import material as material_module
from nomad.normalizing.common import material_id_1d, material_id_2d, material_id_bulk
from nomad.normalizing.material import MaterialNormalizer
from nomad.normalizing.results import ResultsNormalizer
from nomad.units import ureg


class InputSection(SimpleNamespace):
    def get(self, name, default=None):
        return getattr(self, name, default)

    def __getitem__(self, name):
        return getattr(self, name)


class InputArchive:
    def __init__(self, classification):
        self.run = [InputSection(m_cache={'classification': classification})]
        self.results = InputSection(material=None)

    def m_setdefault(self, path):
        assert path == 'results.material'
        if self.results.material is None:
            self.results.material = Material()
        return self.results.material


class NoTopologyNormalizer:
    def __init__(self, *args):
        pass

    def topology(self, material):
        return None


def normalize_material(
    monkeypatch,
    *,
    composition,
    labels,
    structural_type,
    classification,
    spg_number=None,
    conv_atoms=None,
    wyckoff_sets=None,
    symmetry=None,
    springer_material=None,
    prototype=None,
):
    monkeypatch.setattr(material_module, 'TopologyNormalizer', NoTopologyNormalizer)
    archive = InputArchive(classification)
    system = InputSection(
        chemical_composition_hill=composition,
        type=structural_type,
        atoms=InputSection(labels=labels),
        prototype=prototype or [],
        springer_material=springer_material or [],
    )
    normalizer = MaterialNormalizer(
        archive,
        system,
        symmetry,
        spg_number,
        conv_atoms,
        wyckoff_sets,
        properties=None,
        optimade=None,
        logger=None,
    )
    return normalizer.material()


@pytest.mark.parametrize(
    'composition, labels, expected',
    [
        pytest.param('KSi2Br', ['K', 'Si', 'Si', 'Br'], 'KSi2Br', id='inorganic'),
        pytest.param('CHCl3', ['C', 'H', 'Cl', 'Cl', 'Cl'], 'CHCl3', id='organic'),
        pytest.param('CAgO', ['C', 'Ag', 'O'], 'CAgO', id='carbonyl'),
        pytest.param(
            'FeC5O5',
            ['Fe', 'C', 'C', 'C', 'C', 'C', 'O', 'O', 'O', 'O', 'O'],
            'FeC5O5',
            id='inorganic-carbonyl',
        ),
        pytest.param(
            'KCHO3',
            ['C', 'H', 'K', 'O', 'O', 'O'],
            'KHCO3',
            id='special-ordering',
        ),
    ],
)
def test_material_descriptive_formula(monkeypatch, composition, labels, expected):
    material = normalize_material(
        monkeypatch,
        composition=composition,
        labels=labels,
        structural_type='molecule / cluster',
        classification=Class0D,
    )

    assert material.chemical_formula_descriptive == expected


@pytest.mark.parametrize(
    'structural_type, classification, labels, composition, dimensionality, building_block',
    [
        pytest.param('atom', Atom, ['H'], 'H', '0D', None, id='atom'),
        pytest.param(
            'molecule / cluster',
            Class0D,
            ['C', 'O', 'O'],
            'CO2',
            '0D',
            None,
            id='molecule',
        ),
        pytest.param('1D', Class1D, ['C', 'C'], 'C2', '1D', None, id='1d'),
        pytest.param('2D', Class2D, ['C', 'C'], 'C2', '2D', None, id='2d'),
        pytest.param('surface', Surface, ['Al'], 'Al', '2D', 'surface', id='surface'),
        pytest.param(
            '2D',
            Material2D,
            ['C', 'C'],
            'C2',
            '2D',
            '2D material',
            id='2d-material',
        ),
        pytest.param('bulk', Class3D, ['Si'], 'Si', '3D', None, id='bulk'),
    ],
)
def test_material_structure_metadata(
    monkeypatch,
    structural_type,
    classification,
    labels,
    composition,
    dimensionality,
    building_block,
):
    material = normalize_material(
        monkeypatch,
        composition=composition,
        labels=labels,
        structural_type=structural_type,
        classification=classification,
    )

    assert material.structural_type == structural_type
    assert material.dimensionality == dimensionality
    assert material.building_block == building_block
    assert material.elements
    assert material.chemical_formula_hill
    assert material.chemical_formula_reduced
    assert material.chemical_formula_iupac
    assert material.chemical_formula_anonymous
    assert material.chemical_formula_descriptive
    assert material.chemical_formula_reduced_fragments
    assert material.elemental_composition


def test_bulk_material_metadata(monkeypatch):
    wyckoff_sets = [WyckoffSet(wyckoff_letter='a', element='Si', indices=[0])]
    symmetry = InputSection(
        hall_number=517,
        hall_symbol='-P 4 2 3',
        bravais_lattice='cP',
        crystal_system='cubic',
        space_group_number=221,
        international_short_symbol='Pm-3m',
        point_group='m-3m',
    )
    prototype = InputSection(
        aflow_id='AB_cP2_221_a',
        m_cache={
            'prototype_name': 'Si',
            'strukturbericht_designation': '$A4$',
            'prototype_notes': 'not-a-known-structure-name',
        },
    )
    material = normalize_material(
        monkeypatch,
        composition='Si',
        labels=['Si'],
        structural_type='bulk',
        classification=Class3D,
        spg_number=221,
        wyckoff_sets=wyckoff_sets,
        symmetry=symmetry,
        springer_material=[
            {'classification': ['metal'], 'compound_class': ['element']}
        ],
        prototype=[prototype],
    )

    assert material.material_id == material_id_bulk(221, wyckoff_sets)
    assert material.material_name == 'Silicon'
    assert material.functional_type == ['metal']
    assert material.compound_type == ['element']
    assert material.symmetry.space_group_number == 221
    assert material.symmetry.space_group_symbol == 'Pm-3m'
    assert material.symmetry.prototype_aflow_id == 'AB_cP2_221_a'
    assert material.symmetry.prototype_formula == 'Si'
    assert material.symmetry.strukturbericht_designation == 'A4'


def test_material_elemental_composition(monkeypatch):
    material = normalize_material(
        monkeypatch,
        composition='H2O',
        labels=['H', 'H', 'O'],
        structural_type='molecule / cluster',
        classification=Class0D,
    )
    composition = {item.element: item for item in material.elemental_composition}

    assert composition['H'].atomic_fraction == pytest.approx(2 / 3)
    assert composition['H'].mass_fraction == pytest.approx(0.111898, rel=1e-5)
    assert composition['H'].mass.to(ureg.amu).magnitude == pytest.approx(1.00794)
    assert composition['O'].atomic_fraction == pytest.approx(1 / 3)
    assert composition['O'].mass_fraction == pytest.approx(0.888101, rel=1e-5)
    assert composition['O'].mass.to(ureg.amu).magnitude == pytest.approx(15.9994)


def test_material_id_generation(monkeypatch):
    one_d_atoms = Atoms(
        symbols=['C', 'C'],
        positions=[[0, 0, 0], [1.2, 0, 0]],
        cell=[[2.4, 0, 0], [0, 10, 0], [0, 0, 10]],
        pbc=[True, False, False],
    )
    one_d = normalize_material(
        monkeypatch,
        composition='C2',
        labels=['C', 'C'],
        structural_type='1D',
        classification=Class1D,
        conv_atoms=one_d_atoms,
    )
    assert one_d.material_id == material_id_1d(one_d_atoms)

    wyckoff_sets = [WyckoffSet(wyckoff_letter='c', element='C', indices=[0, 1])]
    two_d = normalize_material(
        monkeypatch,
        composition='C2',
        labels=['C', 'C'],
        structural_type='2D',
        classification=Class2D,
        spg_number=191,
        wyckoff_sets=wyckoff_sets,
    )
    assert two_d.material_id == material_id_2d(191, wyckoff_sets)


def test_material_from_measurement_sample():
    archive = EntryArchive(results=Results(material=Material(elements=[])))
    normalizer = ResultsNormalizer()
    normalizer.entry_archive = archive

    normalizer.normalize_sample(
        InputSection(elements=[], chemical_formula='BaFe2As2', name=None)
    )

    material = archive.results.material
    assert material.chemical_formula_descriptive == 'BaFe2As2'
    assert set(material.elements) == {'As', 'Ba', 'Fe'}
    assert material.chemical_formula_reduced == 'As2BaFe2'
    assert material.chemical_formula_hill == 'As2BaFe2'
    assert material.chemical_formula_iupac == 'BaFe2As2'
    assert material.elemental_composition
