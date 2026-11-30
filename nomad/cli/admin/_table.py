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

from collections.abc import Iterable, Sequence
from itertools import zip_longest


def format_table(headers: Sequence[str], rows: Iterable[Sequence[object]]) -> str:
    """Render an admin CLI table with blank missing values and aligned integer counts.

    Numeric-looking strings are kept as text. Each row must match the header width.
    """
    widths = [len(header) + 2 for header in headers]
    numeric_columns = [False] * len(headers)
    body: list[tuple[str, ...]] = []
    for row in rows:
        cells = []
        for i, (_, value) in enumerate(zip(headers, row, strict=True)):
            lines = ('' if value is None else str(value).strip()).splitlines() or ['']
            widths[i] = max(widths[i], *(len(line) for line in lines))
            numeric_columns[i] |= isinstance(value, int) and not isinstance(value, bool)
            cells.append(lines)
        body.extend(zip_longest(*cells, fillvalue=''))

    def render(cells: Sequence[str]) -> str:
        return '  '.join(
            cell.rjust(width) if numeric else cell.ljust(width)
            for cell, width, numeric in zip(cells, widths, numeric_columns)
        ).rstrip()

    separator = '  '.join('-' * width for width in widths)
    return '\n'.join([render(headers), separator, *(render(row) for row in body)])
