# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""
This is a brief example on how use requests with authentication to talks to the NOMAD API.
"""

import requests

from nomad.client import Auth
from nomad.config import config

nomad_url = config.client.url
user = 'yourusername'
password = 'yourpassword'

# create an auth object
auth = Auth(user=user, password=password)

# simple search request to print number of user entries
response = requests.get(f'{nomad_url}/v1/entries', params=dict(owner='user'), auth=auth)
print(response.json()['data'])
