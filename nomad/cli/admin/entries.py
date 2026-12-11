# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

import click

from .admin import admin


@admin.group(help='Entry related commands')
def entries():
    pass


@entries.command(help='Delete selected entries from mongo and elastic')
@click.argument('ENTRIES', nargs=-1)
@click.option(
    '--skip-es', help='Keep the elastic index version of the data.', is_flag=True
)
@click.option('--skip-mongo', help='Keep uploads and entries in mongo.', is_flag=True)
def rm(entries, skip_es, skip_mongo):
    from nomad import infrastructure, search
    from nomad import processing as proc

    infrastructure.setup_mongo()
    infrastructure.setup_elastic()

    print(f'{len(entries)} entries selected, deleting ...')

    if not skip_es:
        for entry in entries:
            search.delete_entry(entry_id=entry, refresh=True)

    if not skip_mongo:
        proc.Entry.objects(entry_id__in=entries).delete()  # type: ignore
