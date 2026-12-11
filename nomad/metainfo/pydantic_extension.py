# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""
Allows to create pydantic models from section definitions.
"""

from typing import cast

from pydantic import Field, create_model

from . import DefinitionAnnotation
from .data_type import to_pydantic_type
from .metainfo import Definition, Quantity, Section


class PydanticModel(DefinitionAnnotation):
    """
    This annotation class can be used to extend metainfo sections. It will create a
    pydantic model from the section definition. Its a SectionAnnotation and allows
    to create pydantic model instances from section instances.

    Attributes:
        model: The pydantic model that represents the section definition.
    """

    def __init__(self):
        super().__init__()
        self.model = None

    def to_pydantic(self, section):
        """Returns the pydantic model instance for the given section."""
        return self.model(section)

    def init_annotation(self, definition: Definition):
        section_definition = cast(Section, definition)
        name = section_definition.name

        def create_field(quantity: Quantity):
            return to_pydantic_type(quantity.type), Field(
                quantity.default, description=quantity.description
            )

        fields = {
            name: create_field(quantity)
            for name, quantity in section_definition.all_quantities.items()
        }
        model_config = {'from_attributes': True}

        self.model = create_model(name, __config__=model_config, **fields)  # type: ignore
        self.initialized = True
