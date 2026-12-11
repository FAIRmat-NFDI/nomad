# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

import re

import ase.data
import numpy as np
from matid.classification.classifications import (
    Atom,
    Class0D,
    Class1D,
    Class2D,
    Class3D,
    Material2D,
    Surface,
)

from nomad import atomutils
from nomad.atomutils import Formula
from nomad.datamodel.results import Material, Symmetry, structure_name_map
from nomad.normalizing.common import material_id_1d, material_id_2d, material_id_bulk
from nomad.normalizing.topology import TopologyNormalizer


class MaterialNormalizer:
    def __init__(
        self,
        entry_archive,
        repr_system,
        repr_symmetry,
        spg_number,
        conv_atoms,
        wyckoff_sets,
        properties,
        optimade,
        logger,
    ):
        self.entry_archive = entry_archive
        self.repr_system = repr_system
        self.repr_method = None
        self.spg_number = spg_number
        self.conv_atoms = conv_atoms
        self.wyckoff_sets = wyckoff_sets
        self.properties = properties
        self.optimade = optimade
        self.repr_symmetry = repr_symmetry
        self.structural_type = None
        self.run = entry_archive.run[0]
        self.logger = logger

    def material(self) -> Material:
        """Returns a populated Material subsection."""
        material = self.entry_archive.m_setdefault('results.material')

        if self.repr_system:
            try:
                formula = Formula(self.repr_system.chemical_composition_hill)
                formula.populate(material, descriptive_format='descriptive')
                self.structural_type = self.repr_system.type
                material.structural_type = self.repr_system.type
                dimensionality_map = {
                    Class3D: '3D',
                    Atom: '0D',
                    Class0D: '0D',
                    Class1D: '1D',
                    Class2D: '2D',
                    Surface: '2D',
                    Material2D: '2D',
                }
                classification = self.run.m_cache.get('classification')
                material.dimensionality = dimensionality_map.get(classification)
                building_block_map = {
                    Surface: 'surface',
                    Material2D: '2D material',
                }
                material.building_block = building_block_map.get(classification)
                labels = self.repr_system.atoms.labels
                symbols, reduced_counts = atomutils.get_hill_decomposition(
                    labels, reduced=True
                )
                material.chemical_formula_reduced_fragments = [
                    '{}{}'.format(n, int(c) if c != 1 else '')
                    for n, c in zip(symbols, reduced_counts)
                ]
            except Exception as e:
                self.logger.error('issue in creating formula information', exc_info=e)

        material.symmetry = self.symmetry()

        if self.structural_type == 'bulk':
            material.material_id = material_id_bulk(self.spg_number, self.wyckoff_sets)
            material.material_name = self.material_name(symbols, reduced_counts)
            classes = self.material_classification()
            if classes:
                material.functional_type = classes.get('material_class_springer')
                material.compound_type = classes.get('compound_class_springer')
        if self.structural_type == '2D':
            material.material_id = material_id_2d(self.spg_number, self.wyckoff_sets)
        elif self.structural_type == '1D':
            material.material_id = material_id_1d(self.conv_atoms)

        topology = TopologyNormalizer(
            self.entry_archive,
            self.repr_system,
            self.repr_symmetry,
            self.conv_atoms,
            self.logger,
        ).topology(material)
        if topology:
            material.topology.extend(topology)

        return material

    def material_classification(self) -> dict[str, list[str]]:
        try:
            sec_springer = self.repr_system['springer_material'][0]
        except Exception:
            return None

        classes: dict[str, list[str]] = {}
        try:
            classifications = sec_springer['classification']
        except KeyError:
            pass
        else:
            classes['material_class_springer'] = classifications
        try:
            compound_classes = sec_springer['compound_class']
        except KeyError:
            pass
        else:
            classes['compound_class_springer'] = compound_classes
        return classes

    def material_name(
        self, symbols: list | np.ndarray, counts: list | np.ndarray
    ) -> str:
        if symbols is None or counts is None:
            return None
        name = None
        # Systems with one element are named after it
        if len(symbols) == 1:
            number = ase.data.atomic_numbers[symbols[0]]
            name = ase.data.atomic_names[number]
        # Binary systems have specific names
        elif len(symbols) == 2:
            atomicnumbers = [ase.data.atomic_numbers[i] for i in symbols]
            names = [ase.data.atomic_names[i] for i in atomicnumbers]

            # Non-metal elements are anions in the binary compounds and receive the -ide suffix
            if names[1] == 'Antimony':
                names[1] = names[1][:-1] + 'ide'
            if names[1] == 'Arsenic':
                names[1] = names[1][:-1] + 'de'
            if names[1] == 'Boron' or names[1] == 'Carbon':
                names[1] = names[1][:-2] + 'ide'
            if (
                names[1] == 'Chlorine'
                or names[1] == 'Germanium'
                or names[1] == 'Selenium'
                or names[1] == 'Bromine'
                or names[1] == 'Tellurium'
                or names[1] == 'Iodine'
                or names[1] == 'Polonium'
                or names[1] == 'Astatine'
                or names[1] == 'Fluorine'
            ):
                names[1] = names[1][:-2] + 'de'
            if names[1] == 'Silicon' or names[1] == 'Sulfur':
                names[1] = names[1][:-2] + 'ide'
            if (
                names[1] == 'Nitrogen'
                or names[1] == 'Oxygen'
                or names[1] == 'Hydrogen'
                or names[1] == 'Phosphorus'
            ):
                names[1] = names[1][:-4] + 'ide'

            name = names[0] + ' ' + names[1]

            if (
                names[1] == 'Fluoride'
                or names[1] == 'Chloride'
                or names[1] == 'Bromide'
                or names[1] == 'Iodide'
                or names[1] == 'Hydride'
            ):
                # Non-metals with elements of variable valence, therefore we remove alkaline and
                # alkaline-earth elements, which have fixed valence
                # Only the most electronegative non-metals are supposed to make ionic compounds
                if (
                    names[0] != 'Lithium'
                    and names[0] != 'Sodium'
                    and names[0] != 'Potassium'
                    and names[0] != 'Rubidium'
                    and names[0] != 'Cesium'
                    and names[0] != 'Francium'
                    and names[0] != 'Beryllium'
                    and names[0] != 'Magnesium'
                    and names[0] != 'Calcium'
                    and names[0] != 'Strontium'
                    and names[0] != 'Barium'
                    and names[0] != 'Radium'
                    and names[0] != 'Aluminum'
                ):
                    if counts[1] == 2:
                        name = names[0] + '(II)' + ' ' + names[1]
                    elif counts[1] == 3:
                        name = names[0] + '(III)' + ' ' + names[1]
                    elif counts[1] == 4:
                        name = names[0] + '(IV)' + ' ' + names[1]
                    elif counts[1] == 5:
                        name = names[0] + '(V)' + ' ' + names[1]
                    elif counts[1] == 6:
                        name = names[0] + '(VI)' + ' ' + names[1]
                    elif counts[1] == 7:
                        name = names[0] + '(VII)' + ' ' + names[1]

            if names[1] == 'Oxide' or names[1] == 'Sulfide' or names[1] == 'Selenide':
                if (
                    names[0] != 'Lithium'
                    and names[0] != 'Sodium'
                    and names[0] != 'Potassium'
                    and names[0] != 'Rubidium'
                    and names[0] != 'Cesium'
                    and names[0] != 'Francium'
                    and names[0] != 'Beryllium'
                    and names[0] != 'Magnesium'
                    and names[0] != 'Calcium'
                    and names[0] != 'Strontium'
                    and names[0] != 'Barium'
                    and names[0] != 'Radium'
                    and names[0] != 'Aluminum'
                ):
                    if counts[0] == 1 and counts[1] == 1:
                        name = names[0] + '(II)' + ' ' + names[1]
                    elif counts[0] == 2 and counts[1] == 1:
                        name = names[0] + '(I)' + ' ' + names[1]
                    elif counts[0] == 1 and counts[1] == 2:
                        name = names[0] + '(IV)' + ' ' + names[1]
                    elif counts[0] == 2 and counts[1] == 3:
                        name = names[0] + '(III)' + ' ' + names[1]
                    elif counts[0] == 2 and counts[1] == 5:
                        name = names[0] + '(V)' + ' ' + names[1]
                    elif counts[0] == 1 and counts[1] == 3:
                        name = names[0] + '(VI)' + ' ' + names[1]
                    elif counts[0] == 2 and counts[1] == 7:
                        name = names[0] + '(VII)' + ' ' + names[1]

            if names[1] == 'Nitride' or names[1] == 'Phosphide':
                if (
                    names[0] != 'Lithium'
                    and names[0] != 'Sodium'
                    and names[0] != 'Potassium'
                    and names[0] != 'Rubidium'
                    and names[0] != 'Cesium'
                    and names[0] != 'Francium'
                    and names[0] != 'Beryllium'
                    and names[0] != 'Magnesium'
                    and names[0] != 'Calcium'
                    and names[0] != 'Strontium'
                    and names[0] != 'Barium'
                    and names[0] != 'Radium'
                    and names[0] != 'Aluminum'
                ):
                    if counts[0] == 1 and counts[1] == 1:
                        name = names[0] + '(III)' + ' ' + names[1]
                    if counts[0] == 1 and counts[1] == 2:
                        name = names[0] + '(VI)' + ' ' + names[1]
                    elif counts[0] == 3 and counts[1] == 2:
                        name = names[0] + '(II)' + ' ' + names[1]
                    elif counts[0] == 3 and counts[1] == 4:
                        name = names[0] + '(IV)' + ' ' + names[1]
                    elif counts[0] == 3 and counts[1] == 5:
                        name = names[0] + '(V)' + ' ' + names[1]
                    elif counts[0] == 3 and counts[1] == 7:
                        name = names[0] + '(VII)' + ' ' + names[1]

            if names[1] == 'Carbide':
                if (
                    names[0] != 'Lithium'
                    and names[0] != 'Sodium'
                    and names[0] != 'Potassium'
                    and names[0] != 'Rubidium'
                    and names[0] != 'Cesium'
                    and names[0] != 'Francium'
                    and names[0] != 'Beryllium'
                    and names[0] != 'Magnesium'
                    and names[0] != 'Calcium'
                    and names[0] != 'Strontium'
                    and names[0] != 'Barium'
                    and names[0] != 'Radium'
                    and names[0] != 'Aluminum'
                ):
                    if counts[0] == 1 and counts[1] == 1:
                        name = names[0] + '(IV)' + ' ' + names[1]
                    if counts[0] == 2 and counts[1] == 1:
                        name = names[0] + '(II)' + ' ' + names[1]
                    if counts[0] == 4 and counts[1] == 1:
                        name = names[0] + '(I)' + ' ' + names[1]
                    if counts[0] == 4 and counts[1] == 3:
                        name = names[0] + '(III)' + ' ' + names[1]
                    if counts[0] == 4 and counts[1] == 5:
                        name = names[0] + '(V)' + ' ' + names[1]
                    if counts[0] == 2 and counts[1] == 3:
                        name = names[0] + '(VI)' + ' ' + names[1]
                    if counts[0] == 4 and counts[1] == 7:
                        name = names[0] + '(VII)' + ' ' + names[1]

        return name

    def symmetry(self) -> Symmetry:
        """Returns a populated Symmetry subsection."""
        result = Symmetry()
        filled = False

        if self.repr_symmetry:
            result.hall_number = self.repr_symmetry.hall_number
            result.hall_symbol = self.repr_symmetry.hall_symbol
            result.bravais_lattice = self.repr_symmetry.bravais_lattice
            result.crystal_system = self.repr_symmetry.crystal_system
            result.space_group_number = self.repr_symmetry.space_group_number
            result.space_group_symbol = self.repr_symmetry.international_short_symbol
            result.point_group = self.repr_symmetry.point_group
            filled = True

        # Fill in prototype information. SystemNormalizer has cached many of
        # the values during it's own analysis. These cached values are used
        # here.
        proto = self.repr_system.prototype if self.repr_system else None
        proto = proto[0] if proto else None
        if proto:
            # Prototype id and formula
            result.prototype_aflow_id = proto.aflow_id
            result.prototype_formula = proto.m_cache.get('prototype_name')

            # Strukturbericht: replace LaTeX with plain text
            strukturbericht = proto.m_cache.get('strukturbericht_designation')
            if strukturbericht:
                strukturbericht = re.sub('[$_{}]', '', strukturbericht)
                result.strukturbericht_designation = strukturbericht

            # Structure name. Only relevant information hidden in 'notes' is
            # handed over TODO: review and eventually add more -ites which
            # are commonly used (see wurzite)
            note = proto.m_cache.get('prototype_notes')
            if note:
                result.structure_name = structure_name_map.get(note, None)

            filled = True

        if filled:
            return result
        return None
