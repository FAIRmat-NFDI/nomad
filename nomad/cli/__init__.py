# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""
Command line interface (CLI) for nomad. Provides a group/sub-command structure, think git,
that offers various functionality to the command line user.

Use it from the command line with ``nomad --help`` or ``python -m nomad.cli --help`` to learn
more.
"""

from .config_files import apply_config_files_from_argv

apply_config_files_from_argv()

from . import dev, parse, client, admin, clean  # noqa: E402
from .cli import run_cli, cli  # noqa: E402
