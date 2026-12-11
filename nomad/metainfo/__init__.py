# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""
The NOMAD meta-info allows to define schemas for physics data independent of the used
storage format. It allows to define physics quantities with types, complex shapes
(vectors, matrices, etc.), units, links, and descriptions. It allows to organize large
amounts of these quantities in containment hierarchies of extendable sections, references
between sections, and additional quantity categories.

NOMAD uses the meta-info to define all archive data, repository meta-data, (and encyclopedia
data). The meta-info provides a convenient Python interface to create,
manipulate, and access data. We also use it to map data to various storage formats,
including JSON, mongodb, and elastic search.
"""

from .metainfo import (
    MSectionBound,
    MSection,
    MCategory,
    Definition,
    Attribute,
    Property,
    Quantity,
    SubSection,
    Section,
    Category,
    Package,
    SchemaPackage,
    MEnum,
    MProxy,
    MetainfoError,
    DeriveError,
    MetainfoReferenceError,
    Reference,
    MSectionReference,
    QuantityReference,
    m_package,
    SectionProxy,
    derived,
    constraint,
    units,
)
from .annotation import (
    Annotation,
    DefinitionAnnotation,
    SectionAnnotation,
    AnnotationModel,
)
from .data_type import (
    Any,
    Bytes,
    Callable,
    Capitalized,
    Datatype,
    Datetime,
    Dimension,
    Enum,
    ExactNumber,
    File,
    InexactNumber,
    JSON,
    NonPrimitive,
    Number,
    Primitive,
    Unit,
    URL,
)


def __getattr__(name):
    if name == 'Context':
        from nomad.utils.structlogging import get_logger

        logger = get_logger(__name__)
        logger.warn(
            'Context import from nomad.metainfo is deprecated. Please import from nomad.datamodel instead.',
            stack_info=True,
        )

        from nomad.datamodel import Context

        # Cache the context in globals to avoid running this again.
        globals()['Context'] = Context
        return Context

    raise ImportError(f"cannot import name '{name}' from 'nomad.metainfo'")
