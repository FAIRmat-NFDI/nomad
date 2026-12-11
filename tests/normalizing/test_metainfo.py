# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

import numpy as np

from nomad.client import normalize_all
from nomad.datamodel import EntryArchive, EntryData
from nomad.metainfo import Quantity, SubSection


def test_normalizer_level():
    class SubSection0(EntryData):
        number = Quantity(type=np.int32)

        def normalize(self, archive, logger):
            archive.data.numbers = np.append(archive.data.numbers, self.number)

    class SubSection1(SubSection0):
        sub_section = SubSection(sub_section=SubSection0)
        normalizer_level = 2

    class SubSection2(SubSection0):
        sub_section = SubSection(sub_section=SubSection0)
        normalizer_level = 1

    class Root(EntryData):
        numbers = Quantity(type=np.int32, shape=['*'])
        sub_section_0 = SubSection(sub_section=SubSection0)
        sub_section_1 = SubSection(sub_section=SubSection1)
        sub_section_2 = SubSection(sub_section=SubSection2, repeats=True)

    archive = EntryArchive(data=Root(numbers=[]))
    archive.data.sub_section_0 = SubSection0(number=5)
    archive.data.sub_section_1 = SubSection1(
        sub_section=SubSection0(number=1), number=2
    )
    archive.data.sub_section_2.append(
        SubSection2(sub_section=SubSection0(number=3), number=4)
    )
    archive.data.sub_section_2.append(
        SubSection2(sub_section=SubSection0(number=6), number=7)
    )

    normalize_all(archive)
    assert (archive.data.numbers == [5, 3, 4, 6, 7, 1, 2]).all()
