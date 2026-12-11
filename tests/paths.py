# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""Paths to checked-in test inputs, independent of the working directory."""

from pathlib import Path

_TESTS_DIR = Path(__file__).resolve().parent
TEST_DATA_DIR = _TESTS_DIR / 'data'
EXAMPLES_DIR = _TESTS_DIR.parent / 'examples'
