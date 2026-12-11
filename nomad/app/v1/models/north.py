# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

from enum import StrEnum

from pydantic import BaseModel

from nomad.config.models.north import NORTHTool


class ToolModel(NORTHTool):
    name: str


class StateEnum(StrEnum):
    running = 'running'
    starting = 'starting'
    stopping = 'stopping'
    stopped = 'stopped'


class ServerModel(BaseModel):
    name: str
    state: StateEnum | None = None
    upload_ids: dict[str, str] | None = None
    # url: str | None = None


class ReadMode(StrEnum):
    ro = 'ro'
    rw = 'rw'


class Kind(StrEnum):
    """Type of the mount. Different spawners may support different types of mounts.
    - bind: in case of Dockerspawner this equivalent to bind mounts. In case of KubeSpawner this equivalent to hostpath mounts.
    - volume: reuse or create a new volume.
    """

    bind = 'bind'
    volume = 'volume'


class Mount(BaseModel):
    source: str
    target: str
    kind: Kind = Kind.bind
    mode: ReadMode = ReadMode.ro
    upload_id: str | None = None


class MountedUpload(BaseModel):
    upload_id: str
    mount_dir: str | None = None
    is_mounted: bool | None = None
