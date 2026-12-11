# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

import os.path
import time

from .api import Auth


def upload_file(
    file_path: str,
    auth: Auth,
    upload_name: str | None = None,
    local_path: bool = False,
    publish: bool = False,
):
    """
    Upload a file to nomad. Will print status information to stdout.

    Arguments:
        file_path: path to the file, absolute or relative to current working directory
        auth: mandatory Auth instance
        upload_name: optional name, default is the file_path's basename
        local_path: allows to process data without upload, requires client to be run on the server
        publish: automatically publish after successful processing

    Returns: The upload_id if successful or None if not.
    """
    from nomad.client import api
    from nomad.processing import ProcessStatus

    if local_path:
        response = api.post(
            'uploads',
            params=dict(local_path=os.path.abspath(file_path), upload_name=upload_name),
            headers={'Accept': 'application/json'},
            auth=auth,
        )
        print(f'process offline: {file_path}')
    else:
        with open(file_path, 'rb') as f:
            response = api.post(
                'uploads',
                params=dict(upload_name=upload_name),
                data=f,
                headers={'Accept': 'application/json'},
                auth=auth,
            )
    if response.status_code != 200:
        print(f'Could not create upload: {response.text}')
        return None
    upload = response.json()['data']

    while upload['process_status'] not in [
        ProcessStatus.SUCCESS,
        ProcessStatus.FAILURE,
    ]:
        response = api.get(f'uploads/{upload["upload_id"]}/entries', auth=auth)
        response_json = response.json()

        upload = response_json['upload']
        total = response_json['pagination']['total']
        failures = response_json['processing_failed']
        successes = response_json['processing_successful']

        ret = (
            '\n'
            if upload['process_status']
            in (ProcessStatus.SUCCESS, ProcessStatus.FAILURE)
            else '\r'
        )

        print(
            f'status: {upload["process_status"]}; parsing: {successes}/{failures}/{total} {ret}',
            end='',
        )

        time.sleep(1)

    if upload['process_status'] == ProcessStatus.FAILURE:
        print('There have been errors:')
        for error in upload['errors']:
            print(f'    {error}')
    elif publish:
        response = api.post(f'uploads/{upload["upload_id"]}/action/publish', auth=auth)
        if response.status_code != 200:
            print(f'Could not publish upload: {response.text}')
            return None

    return upload['upload_id']
