# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

import typing

from nomad.metainfo import MSection, Package, Quantity, SubSection

m_package = Package(name='tabulartree')


class TabularTreeNodeInfo(MSection):
    value = Quantity(type=typing.Any)
    description = Quantity(type=str)
    unit = Quantity(type=str)


class TabularTreeLevel3(MSection):
    name = Quantity(type=str, default='<node name?>')
    info = SubSection(sub_section=TabularTreeNodeInfo)


class TabularTreeLevel2(MSection):
    name = Quantity(type=str, default='<node name?>')
    info = SubSection(sub_section=TabularTreeNodeInfo)
    nodes = SubSection(sub_section=TabularTreeLevel3, repeats=True)


class TabularTreeLevel1(MSection):
    name = Quantity(type=str, default='<node name?>')
    info = SubSection(sub_section=TabularTreeNodeInfo)
    nodes = SubSection(sub_section=TabularTreeLevel2, repeats=True)


class TabularTree(MSection):
    name = Quantity(type=str, default='<node name?>')
    info = SubSection(sub_section=TabularTreeNodeInfo)
    nodes = SubSection(sub_section=TabularTreeLevel1, repeats=True)


m_package.__init_metainfo__()
