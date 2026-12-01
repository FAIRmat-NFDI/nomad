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

"""
The nomad@FAIRDI tests are based on the pytest library. Pytest uses *fixtures* to
modularize setup and teardown of mocks, infrastructure, and other context objects.
The following depicts the used hierarchy of fixtures:

.. image:: /assets/test_fixtures.png

Otherwise the test submodules follow the names of the nomad code modules.
"""

import os

# The config is loaded on import, before pytest fixtures can isolate it. Keep
# only the environment overrides used by integration tests (see .gitlab-ci.yml).
_INTEGRATION_CONFIG_ENV = {
    'NOMAD_ELASTIC_HOST',
    'NOMAD_ELASTIC_PORT',
    'NOMAD_ELASTIC_VERSION',
    'NOMAD_KEYCLOAK_PASSWORD',
    'NOMAD_MONGO_HOST',
    'NOMAD_MONGO_PORT',
    'NOMAD_NORMALIZE_SPRINGER_DB_PATH',
    'NOMAD_SERVICES_API_SECRET',
}
for name in tuple(os.environ):
    if name.startswith('NOMAD_') and name not in _INTEGRATION_CONFIG_ENV:
        del os.environ[name]
# An explicitly empty NOMAD_CONFIG prevents fallback to ./nomad.yaml.
os.environ['NOMAD_CONFIG'] = ''

from nomad.config import config  # noqa: E402


# This should be setup with fixtures with in conftest.py, but it will be too late.
# After importing the api/infrastructure module, the config values have already been used and
# changing them afterwards does not change anything anymore.

# For convenience we test the API with the root deployment base path.
ORIGINAL_API_BASE_PATH = config.services.api_base_path
config.services.api_base_path = '/'
