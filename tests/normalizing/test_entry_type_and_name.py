# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

from types import SimpleNamespace
from unittest.mock import Mock, patch

import pytest

from nomad.datamodel import EntryArchive
from nomad.normalizing.results import ResultsNormalizer


@pytest.mark.parametrize(
    'workflow_name, method_name, initial_entry_type, initial_entry_name, formula, '
    'expected_entry_type, expected_entry_name',
    [
        pytest.param(
            'ExampleWorkflow',
            None,
            None,
            None,
            'H2O',
            'ExampleCode ExampleWorkflow',
            'H2O ExampleCode ExampleWorkflow simulation',
            id='generate type and name',
        ),
        pytest.param(
            'ExampleWorkflow',
            None,
            'ExampleWorkflow',
            'input.dat',
            'H2O',
            'ExampleCode ExampleWorkflow',
            'H2O ExampleCode ExampleWorkflow simulation',
            id='replace workflow type and mainfile name',
        ),
        pytest.param(
            'ExampleWorkflow',
            None,
            'CustomType',
            None,
            'H2O',
            'CustomType',
            'H2O CustomType simulation',
            id='preserve custom type',
        ),
        pytest.param(
            'ExampleWorkflow',
            None,
            None,
            'User-provided name',
            'H2O',
            'ExampleCode ExampleWorkflow',
            'User-provided name',
            id='preserve custom name',
        ),
        pytest.param(
            'SinglePoint',
            'DFT',
            None,
            None,
            'H2O',
            'ExampleCode DFT SinglePoint',
            'H2O ExampleCode DFT SinglePoint simulation',
            id='include method for single point',
        ),
        pytest.param(
            'ExampleWorkflow',
            None,
            None,
            None,
            None,
            'ExampleCode ExampleWorkflow',
            'ExampleCode ExampleWorkflow simulation',
            id='name without formula',
        ),
    ],
)
def test_entry_type_and_name_for_generic_program(
    workflow_name,
    method_name,
    initial_entry_type,
    initial_entry_name,
    formula,
    expected_entry_type,
    expected_entry_name,
):
    """Entry metadata is generated and preserved according to its inputs."""
    material = SimpleNamespace(chemical_formula_descriptive=formula)
    method = SimpleNamespace(
        simulation=SimpleNamespace(program_name='ExampleCode'),
        method_name=method_name,
    )
    archive = Mock(
        spec=EntryArchive,
        metadata=SimpleNamespace(
            optimade=None,
            entry_type=initial_entry_type,
            entry_name=initial_entry_name,
            mainfile='input.dat',
        ),
        results=SimpleNamespace(properties=None, material=None, method=None),
        workflow2=SimpleNamespace(name=workflow_name),
    )
    normalizer = ResultsNormalizer()
    normalizer.entry_archive = archive
    normalizer.section_run = SimpleNamespace(system=[])

    with (
        patch.object(normalizer, 'properties', return_value=(None, None, None, None)),
        patch('nomad.normalizing.results.MaterialNormalizer') as material_normalizer,
        patch('nomad.normalizing.results.MethodNormalizer') as method_normalizer,
    ):
        material_normalizer.return_value.material.return_value = material
        method_normalizer.return_value.method.return_value = method
        normalizer.normalize_run()

    assert archive.metadata.entry_type == expected_entry_type
    assert archive.metadata.entry_name == expected_entry_name
