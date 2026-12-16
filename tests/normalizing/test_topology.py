# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

from types import SimpleNamespace

import numpy as np
import pytest

from nomad.normalizing import topology as topology_module
from nomad.normalizing.topology import TopologyNormalizer
from nomad.units import ureg


class InputSection(SimpleNamespace):
    def get(self, name, default=None):
        return getattr(self, name, default)


class ResultSystem(SimpleNamespace):
    def __getattr__(self, name):
        return None


@pytest.mark.parametrize('periodic', [True, False], ids=['periodic', 'non-periodic'])
def test_topology_calculation_from_synthetic_groups(monkeypatch, periodic):
    atoms = InputSection(
        species=np.array([8, 1, 1, 8, 1, 1]),
        atomic_numbers=None,
        labels=['O', 'H', 'H', 'O', 'H', 'H'],
        positions=np.array(
            [
                [0, 0, 0],
                [1, 0, 0],
                [0, 1, 0],
                [5, 0, 0],
                [6, 0, 0],
                [5, 1, 0],
            ]
        )
        * 1e-10
        * ureg.meter,
        lattice_vectors=np.eye(3) * 10e-10 * ureg.meter,
        periodic=np.full(3, periodic),
    )
    monomer = InputSection(
        label='MON',
        type='monomer',
        atom_indices=[1, 2],
        atoms_group=[],
    )
    monomer_group = InputSection(
        label='MON_GROUP',
        type='monomer_group',
        atom_indices=[1, 2],
        atoms_group=[monomer],
    )
    molecule1 = InputSection(
        label='MOL',
        type='molecule',
        atom_indices=[0, 1, 2],
        atoms_group=[monomer_group],
    )
    molecule2 = InputSection(
        label='MOL',
        type='molecule',
        atom_indices=[3, 4, 5],
        atoms_group=[],
    )
    molecule_group = InputSection(
        label='MOL_GROUP',
        type='molecule_group',
        atom_indices=[0, 1, 2, 3, 4, 5],
        atoms_group=[molecule1, molecule2],
    )
    archive = InputSection(
        run=[
            InputSection(
                method=[],
                system=[InputSection(atoms_group=[molecule_group])],
                m_cache={},
            )
        ]
    )

    monkeypatch.setattr(topology_module, 'System', ResultSystem)
    normalizer = TopologyNormalizer(
        archive,
        InputSection(atoms=atoms),
        repr_symmetry=None,
        conv_atoms=None,
        logger=None,
    )

    topology = normalizer.topology_calculation()

    assert topology is not None
    assert len(topology) == 5
    original, group, molecule, monomer_group, monomer = topology
    assert [system.system_id for system in topology] == [
        f'results/material/topology/{index}' for index in range(5)
    ]
    assert original.system_relation.type == 'root'
    assert original.atoms_ref is atoms
    assert original.atoms_ref.periodic.tolist() == [periodic] * 3
    assert original.chemical_formula_hill == 'H4O2'
    assert original.chemical_formula_reduced == 'H2O'
    assert original.child_systems == [group.system_id]

    assert group.structural_type == 'group'
    assert group.system_relation.type == 'group'
    assert group.indices == [[0, 1, 2, 3, 4, 5]]
    assert group.parent_system == original.system_id
    assert group.child_systems == [molecule.system_id]

    assert molecule.structural_type == 'molecule'
    assert molecule.system_relation.type == 'subsystem'
    assert molecule.indices == [[0, 1, 2], [3, 4, 5]]
    assert molecule.chemical_formula_hill == 'H2O'
    assert molecule.parent_system == group.system_id
    assert molecule.child_systems == [monomer_group.system_id]

    assert monomer_group.structural_type == 'group'
    assert monomer_group.indices == [[1, 2]]
    assert monomer_group.parent_system == molecule.system_id
    assert monomer_group.child_systems == [monomer.system_id]

    assert monomer.structural_type == 'monomer'
    assert monomer.system_relation.type == 'subsystem'
    assert monomer.indices == [[1, 2]]
    assert monomer.chemical_formula_hill == 'H2'
    assert monomer.parent_system == monomer_group.system_id
    assert monomer.child_systems is None

    assert molecule.atomic_fraction == pytest.approx(0.5)
    assert monomer.atomic_fraction == pytest.approx(1 / 3)
