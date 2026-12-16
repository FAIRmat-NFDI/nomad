# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

from types import SimpleNamespace

import pytest

from nomad.datamodel import EntryMetadata
from nomad.normalizing.optimade import OptimadeNormalizer


class SyntheticSection(SimpleNamespace):
    def m_get(self, quantity):
        return getattr(self, quantity)


class SyntheticAtoms:
    labels = 'labels'
    lattice_vectors = 'lattice_vectors'
    positions = 'positions'
    periodic = 'periodic'


class SyntheticSystem:
    chemical_composition_hill = 'chemical_composition_hill'


def make_optimade_archive(formula, atom_labels):
    atoms = SyntheticSection(
        labels=atom_labels,
        lattice_vectors=[[1, 0, 0], [0, 1, 0], [0, 0, 1]],
        positions=[[0, 0, 0] for _ in atom_labels],
        periodic=[True, True, True],
    )
    atoms.m_def = SimpleNamespace(all_sub_sections={})
    system = SyntheticSection(
        atoms=atoms,
        chemical_composition_hill=formula,
        m_def=SimpleNamespace(
            all_sub_sections={
                'atoms': SimpleNamespace(
                    sub_section=SimpleNamespace(section_cls=SyntheticAtoms)
                )
            }
        ),
    )
    run = SyntheticSection(
        system=[system],
        m_def=SimpleNamespace(
            all_sub_sections={
                'system': SimpleNamespace(
                    sub_section=SimpleNamespace(section_cls=SyntheticSystem)
                )
            }
        ),
    )
    return SimpleNamespace(metadata=EntryMetadata(), run=[run])


@pytest.mark.parametrize(
    'formula, atom_labels, expected',
    [
        ('NaClHC', ['Na', 'Cl', 'H', 'C'], 'CHClNa'),
        ('NaClH2', ['Na', 'Cl', 'H', 'H'], 'ClH2Na'),
    ],
)
def test_chemical_formula_hill(formula, atom_labels, expected):
    archive = make_optimade_archive(formula, atom_labels)
    optimade = OptimadeNormalizer().add_optimade_data(archive)

    assert optimade.chemical_formula_hill == expected


@pytest.mark.parametrize(
    'formula, atom_labels, expected',
    [
        ('Na3Cl2H', ['Na', 'Na', 'Na', 'Cl', 'Cl', 'H'], 'A3B2C'),
        (
            'NaNaNaClClHH',
            ['Na', 'Na', 'Na', 'Cl', 'Cl', 'H', 'H'],
            'A3B2C2',
        ),
    ],
)
def test_chemical_formula_anonymous(formula, atom_labels, expected):
    archive = make_optimade_archive(formula, atom_labels)
    optimade = OptimadeNormalizer().add_optimade_data(archive)

    assert optimade.chemical_formula_anonymous == expected


@pytest.mark.parametrize(
    'formula, atom_labels, expected',
    [
        ('Na3Cl2H', ['Na', 'Na', 'Na', 'Cl', 'Cl', 'H'], 'Cl2HNa3'),
        (
            'NaNaNaClClHH',
            ['Na', 'Na', 'Na', 'Cl', 'Cl', 'H', 'H'],
            'Cl2H2Na3',
        ),
    ],
)
def test_chemical_formula_reduced(formula, atom_labels, expected):
    archive = make_optimade_archive(formula, atom_labels)
    optimade = OptimadeNormalizer().add_optimade_data(archive)

    assert optimade.chemical_formula_reduced == expected
