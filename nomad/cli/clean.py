# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

import os
import sys

import click

from .cli import cli


@cli.command(
    help='Cleanse the given path by removing empty folders.',
    name='clean',
)
@click.option(
    '--path',
    type=str,
    help='Cleanse the given path by removing empty folders.',
)
def clean_staging(path):
    if 'staging' not in path:
        print('Path must contain "staging".')
        return

    print(f'Cleaning path: "{path}".')
    print('Are you sure you want to continue? (y/N)', end=' ')
    response = input()
    if response.lower() != 'y':
        print('Exiting...')
        return

    print('Cleaning...')

    def safe_remove(_p):
        try:
            os.rmdir(_p)
        except Exception:  # noqa
            pass

    with click.progressbar(
        os.walk(path, topdown=False),
        label='Directories visited',
        show_pos=True,
        bar_template='%(label)s: %(info)s',
        file=sys.stderr,
    ) as directories:
        for root, folders, _ in directories:
            for folder in folders:
                if not os.listdir(full_path := os.path.join(root, folder)):  # noqa
                    safe_remove(full_path)
