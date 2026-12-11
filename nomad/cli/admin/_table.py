# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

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
