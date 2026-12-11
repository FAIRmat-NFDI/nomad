# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

import importlib

from nomad.config import config

from . import (
    annotations,
)  # Should be imported first to register the annotations before they are used
from .downloads import m_package
from .plot import m_package


class SchemaInterface:
    def __init__(self, entry_point) -> None:
        self._module = None
        self._entry_point = entry_point

    @property
    def module(self):
        if self._module is None:
            self._entry_point.load()
            package = self._entry_point.plugin_package
            self._module = importlib.import_module(package)
        return self._module

    def __getattr__(self, name: str):
        return getattr(self.module, name, None)


simulationworkflowschema, runschema = None, None
config.load_plugins()
for entry_point in config.plugins.entry_points.filtered_values():
    if entry_point.name == 'SimulationWorkflowSchema':
        simulationworkflowschema = SchemaInterface(entry_point)
    elif entry_point.name == 'RunSchema':
        runschema = SchemaInterface(entry_point)

SCHEMA_IMPORT_ERROR = 'Schema not defined.'
