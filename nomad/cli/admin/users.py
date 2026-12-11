# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

import click

from .admin import admin


@admin.group(help="""Add, import, export users.""")
def users():
    pass


@users.command(help='Import users to keycloak from a JSON file.', name='import')
@click.argument('PATH_TO_USERS_FILE', type=str, nargs=1)
def import_command(path_to_users_file):
    import datetime
    import json

    from nomad import datamodel, utils
    from nomad.auth import user_management

    with open(path_to_users_file) as f:
        users = json.load(f)

    logger = utils.get_logger(__name__)

    for user_dict in users:
        try:
            password = user_dict.pop('password')
            user_dict['created'] = datetime.datetime.fromtimestamp(
                user_dict['created'] / 1000
            )
            user = datamodel.User(**user_dict)
            user_management.user_management.add_user(
                user, bcrypt_password=password, invite=False
            )
            print(f'Imported {user.name}')
        except Exception as e:
            logger.error('could not import user', exc_info=e)
