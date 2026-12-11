# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""
Demonstrates how to use requests for a simple query and archive access.
"""

import json

import requests

base_url = 'https://nomad-lab.eu/backend/api/v1'

response = requests.post(
    f'{base_url}/entries/query',
    json={
        'query': {'results.material.elements': {'all': ['Ti', 'O']}},
        'pagination': {'page_size': 1},
        'required': {'include': ['entry_id']},
    },
)
response_json = response.json()
print(json.dumps(response.json(), indent=2))


first_entry_id = response_json['data'][0]['entry_id']
response = requests.post(
    f'{base_url}/entries/{first_entry_id}/archive/query',
    json={
        'required': {
            'workflow': {
                'calculation_result_ref': {
                    'energy': '*',
                    'system_ref': {'chemical_composition': '*'},
                }
            }
        }
    },
)
response_json = response.json()
print(json.dumps(response_json, indent=2))


from nomad.datamodel import EntryArchive
from nomad.metainfo import units

archive = EntryArchive.m_from_dict(response_json['data']['archive'])
result = archive.workflow.results.calculation_result_ref
print(result.system_ref.chemical_composition)
print(result.energy.total.value.to(units('eV')))
