# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

from nomad.config.models.plugins import SchemaPackageEntryPoint
from pydantic import Field


class NomadExampleEntryPoint(SchemaPackageEntryPoint):
    parameter: int = Field(0, description='Custom configuration parameter')

    def load(self):
        from .schema import m_package

        return m_package


nomadexample_schema = NomadExampleEntryPoint(
    name='nomadschemaexample',
    description='Entry point configuration for nomad example schema package.',
)
