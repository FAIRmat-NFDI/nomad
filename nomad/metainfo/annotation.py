# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

from typing import Any, ClassVar, ForwardRef

from pydantic import BaseModel, ConfigDict, Field


class Annotation:
    """Base class for annotations."""

    def m_to_dict(self):
        """
        Returns a JSON serializable representation that is used for exporting the
        annotation to JSON.
        """
        return str(self.__class__.__name__)


class DefinitionAnnotation(Annotation):
    """Base class for annotations for definitions."""

    def __init__(self):
        self.definition = None
        self.initialized: bool = False

    def init_annotation(self, definition):
        self.definition = definition
        self.initialized = True


class SectionAnnotation(DefinitionAnnotation):
    """
    Special annotation class for section definition that allows to auto add annotations
    to section instances.
    """

    def new(self, section) -> dict[str, Any]:
        return {}


Definition = ForwardRef('Definition')


class AnnotationModel(Annotation, BaseModel):
    """
    Base class for defining annotation models. Annotations used with simple dict-based
    values, can be validated by defining and registering a formal pydantic-based
    model.
    """

    m_definition: Definition = Field(  # type: ignore
        None,
        description='The definition that this annotation is annotating.',
        exclude=True,
    )

    m_error: str | None = Field(
        None, description='Holds a potential validation error.', exclude=True
    )

    m_registry: ClassVar[dict[str, type[AnnotationModel]]] = {}
    """ A static member that holds all currently known annotations with pydantic model. """

    def m_to_dict(self, *args, **kwargs):
        return self.model_dump(exclude_unset=True)

    model_config = ConfigDict(
        extra='allow',
        validate_assignment=True,
        arbitrary_types_allowed=True,
        use_enum_values=True,
    )
