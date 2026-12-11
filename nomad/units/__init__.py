# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

import os
from pint import UnitRegistry

ureg: UnitRegistry = UnitRegistry(
    os.path.join(os.path.dirname(__file__), 'default_en.txt')
)
