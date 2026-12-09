#
# Copyright The NOMAD Authors.
#
# This file is part of NOMAD. See https://nomad-lab.eu for further info.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#

import pytest
from ase.data import chemical_symbols

from nomad.atomutils import Formula
from nomad.datamodel.results import ElementalComposition, Material


@pytest.mark.parametrize(
    'format, formula, expected_formula',
    [
        pytest.param('hill', 'BrBaHCoCIH', 'CH2BaBrCoI', id='large number of elements'),
        pytest.param('hill', 'HCO', 'CHO', id='carbon, hydrogen and others'),
        pytest.param('hill', 'HC', 'CH', id='carbon and hydrogen'),
        pytest.param('hill', 'OC', 'CO', id='carbon and others'),
        pytest.param('hill', 'HAl', 'AlH', id='hydrogen and others'),
        pytest.param('hill', 'TiO', 'OTi', id='no carbon or hydrogen'),
        pytest.param(
            'hill', 'Cu2ZnSn0.5Ge0.5Se4', 'Cu4GeSe8SnZn2', id='non-integer coefficients'
        ),
        pytest.param('hill', 'C2HOZa', 'C2HOX', id='unknown species'),
        pytest.param(
            'iupac', 'AsGa', 'GaAs', id='ordering across periodic table groups'
        ),
        pytest.param(
            'iupac', 'CSi', 'SiC', id='ordering within same periodic table group'
        ),
        pytest.param('iupac', 'ClHe', 'HeCl', id='halogens in the beginning'),
        pytest.param('iupac', 'PoH', 'HPo', id='hydrogen exception'),
        pytest.param('iupac', 'HN', 'NH', id='hydrogen exception'),
        pytest.param('iupac', 'CAc', 'AcC', id='actinide'),
        pytest.param('iupac', 'CLa', 'LaC', id='lanthanide'),
        pytest.param('iupac', 'H2O', 'H2O', id='iupac gcd 1'),
        pytest.param('iupac', 'H2O2', 'HO', id='iupac gcd 2'),
        pytest.param('iupac', 'Mg6O3', 'Mg2O', id='iupac gcd 3'),
        pytest.param(
            'iupac',
            'Cu2ZnSn0.5Ge0.5Se4',
            'Cu4Zn2SnGeSe8',
            id='non-integer coefficients',
        ),
        pytest.param('iupac', 'C2HOZa', 'C2HOX', id='unknown species'),
        # Ordering cases from the upstream pymatgen composition tests.
        pytest.param('iupac', 'H6CN', 'CNH6', id='carbon nitrogen hydrogen ordering'),
        pytest.param(
            'iupac', 'H6CN0.5', 'C2NH12', id='fractional nitrogen coefficient'
        ),
        pytest.param('descriptive', 'O3CCa', 'CaCO3', id='inorganic carbon compound'),
        pytest.param('descriptive', 'H4C2', 'C2H4', id='organic compound'),
        pytest.param('descriptive', 'O3CHNa', 'NaHCO3', id='special descriptive order'),
        pytest.param('reduced', 'H2O', 'H2O', id='reduced gcd 1'),
        pytest.param('reduced', 'H2O2', 'HO', id='reduced gcd 2'),
        pytest.param('reduced', 'Mg6O3', 'Mg2O', id='reduced gcd 3'),
        pytest.param('reduced', 'H2O', 'H2O', id='original order'),
        pytest.param('reduced', 'OH2', 'H2O', id='reversed order'),
        pytest.param(
            'reduced',
            'Cu2ZnSn0.5Ge0.5Se4',
            'Cu4GeSe8SnZn2',
            id='non-integer coefficients',
        ),
        pytest.param('reduced', 'C2HOZa', 'C2HOX', id='unknown species'),
        pytest.param('anonymous', 'HO', 'AB', id='anonymous gcd 1'),
        pytest.param('anonymous', 'O2H2', 'AB', id='anonymous gcd 2'),
        pytest.param('anonymous', 'Mg6O3', 'A2B', id='anonymous gcd 3'),
        pytest.param('anonymous', 'H2O', 'A2B', id='original order'),
        pytest.param('anonymous', 'OH2', 'A2B', id='reversed order'),
        pytest.param(
            'anonymous', 'Cu2ZnSn0.5Ge0.5Se4', 'A8B4C2DE', id='non-integer coefficients'
        ),
        pytest.param('anonymous', 'C2HOZa', 'A2BCD', id='unknown species'),
        pytest.param(
            'original', 'CsPbBr0.9I2.1', 'CsPbBr0.9I2.1', id='original formula'
        ),
    ],
)
def test_formula(formula, format, expected_formula):
    assert Formula(formula).format(format) == expected_formula


@pytest.mark.parametrize(
    'formula, expected',
    [
        pytest.param('Ca(OH)2', {'Ca': 1, 'O': 2, 'H': 2}, id='integer group'),
        pytest.param('C(2)O(1)', {'C': 2, 'O': 1}, id='parenthesized counts'),
        pytest.param('Fe2.0O3.0', {'Fe': 2, 'O': 3}, id='decimal integers'),
        pytest.param('Li0.5Li0.5O0.5', {'Li': 2, 'O': 1}, id='repeated symbol'),
        pytest.param('Li.5O0.25', {'Li': 2, 'O': 1}, id='decimal without leading zero'),
        pytest.param('C0.5O0', {'C': 1}, id='zero coefficient'),
        pytest.param('Za0.5O', {'X': 1, 'O': 2}, id='fractional unknown species'),
    ],
)
def test_formula_counts(formula, expected):
    assert Formula(formula).count() == expected


def test_invalid_fractional_formula():
    with pytest.raises(ValueError):
        Formula('Fe0.5oops')


# Adapted from materialsproject/pymatgen-core, tests/core/test_composition.py,
# TestComposition.test_integer_formula. Assert NOMAD counts, not pymatgen's
# polyanion notation or formula scale factor.
@pytest.mark.parametrize(
    'formula, expected',
    [
        ('Li1.5Si0.5', {'Li': 3, 'Si': 1}),
        ('Li0.5O0.25', {'Li': 2, 'O': 1}),
        ('O0.25', {'O': 2}),
        ('Li0.16666667B1.0H1.0', {'Li': 1, 'B': 6, 'H': 6}),
        ('H6CN0.5', {'C': 2, 'N': 1, 'H': 12}),
        ('Li0.5O0.5', {'Li': 2, 'O': 2}),  # Same peroxide convention as Li4O4 upstream.
        ('Li4O4', {'Li': 4, 'O': 4}),  # ASE still handles integer inputs first.
    ],
)
def test_formula_counts_pymatgen_regression(formula, expected):
    assert Formula(formula).count() == expected


def test_iupac_ordering_element_coverage():
    # pymatgen's test_periodic_table.py checks IUPAC ranks for H through Lr.
    symbols = chemical_symbols[1:104]
    formula = Formula(''.join(reversed(symbols)))
    assert Formula(formula.format('iupac')).count() == dict.fromkeys(symbols, 1)


@pytest.mark.parametrize(
    'formula, expected_atomic_fractions, expected_mass_fractions',
    [
        pytest.param(
            'C1H4',
            {'C': 1 / 5, 'H': 4 / 5},
            {'C': 0.74868193531416, 'H': 0.25131806468583995},
            id='integer coefficients',
        ),
        pytest.param(
            'CsPbBr0.9I2.1',
            {'Cs': 0.2, 'Pb': 0.2, 'Br': 0.18, 'I': 0.42},
            {
                'Cs': 0.1958759619200085,
                'Pb': 0.3053712148720797,
                'I': 0.3927666098979466,
                'Br': 0.10598621330996522,
            },
            id='non-integer coefficients',
        ),
        pytest.param(
            'HOH',
            {'H': 2 / 3, 'O': 1 / 3},
            {'H': 0.11189834407236525, 'O': 0.8881016559276348},
            id='multiple element occurrences',
        ),
        pytest.param(
            'TiX4', {'Ti': 0.2, 'X': 0.8}, {'Ti': None, 'X': None}, id='unknown species'
        ),
    ],
)
def test_formula_fractions(formula, expected_atomic_fractions, expected_mass_fractions):
    formula_obj = Formula(formula)
    assert formula_obj.atomic_fractions() == expected_atomic_fractions
    mass_fractions = formula_obj.mass_fractions()
    assert set(mass_fractions) == set(expected_mass_fractions)
    for element in expected_mass_fractions:
        assert mass_fractions[element] == pytest.approx(
            expected_mass_fractions[element]
        )


@pytest.mark.parametrize(
    'formula, descriptive_format, expected_formula, elements',
    [
        pytest.param(
            'OH2', 'reduced', 'H2O', ['H', 'O'], id='reduced descriptive formula'
        ),
        pytest.param(
            'I2Pb', 'iupac', 'PbI2', ['Pb', 'I'], id='iupac descriptive formula'
        ),
        pytest.param(
            'I2Pb', 'original', 'I2Pb', ['Pb', 'I'], id='original descriptive formula'
        ),
        pytest.param('I2Pb', None, None, ['Pb', 'I'], id='no descriptive formula'),
    ],
)
def test_formula_populate(formula, descriptive_format, expected_formula, elements):
    material = Material()
    formula_object = Formula(formula)
    formula_object.populate(material, descriptive_format=descriptive_format)

    assert material.chemical_formula_descriptive == expected_formula
    assert sorted(material.elements) == sorted(elements)
    assert material.chemical_formula_hill is not None
    assert material.chemical_formula_reduced is not None
    assert material.chemical_formula_iupac is not None
    assert material.chemical_formula_anonymous is not None


@pytest.mark.parametrize(
    'formula, material',
    [
        pytest.param('Si', Material(elements=['Si']), id='elements'),
        pytest.param(
            'Si2',
            Material(elemental_composition=[ElementalComposition(element='Si')]),
            id='elemental_composition',
        ),
        pytest.param(
            'Si2', Material(chemical_formula_hill='Si'), id='chemical_formula_hill'
        ),
        pytest.param(
            'Si2',
            Material(chemical_formula_reduced='Si'),
            id='chemical_formula_reduced',
        ),
        pytest.param(
            'Si2', Material(chemical_formula_iupac='Si'), id='chemical_formula_iupac'
        ),
        pytest.param(
            'Si2',
            Material(chemical_formula_anonymous='Si'),
            id='chemical_formula_anonymous',
        ),
    ],
)
def test_formula_populate_overwrite_exception(formula, material):
    formula_object = Formula(formula)
    with pytest.raises(ValueError):
        formula_object.populate(material, descriptive_format='original')
