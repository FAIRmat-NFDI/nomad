# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

import tarfile

from .file_parser import FileParser


class TarParser(FileParser):
    def __init__(self, mainfile=None, logger=None):
        super().__init__(mainfile, logger, tarfile.open)
        self._names_map = None

    @property
    def names_map(self):
        if self._names_map is None:
            if self.mainfile_obj is not None:
                self._names_map = {f.lower(): f for f in self.mainfile_obj.getnames()}
        return self._names_map

    def parse(self, key):
        if self._results is None:
            self._results = dict()

        if self.mainfile_obj is None:
            return

        name = self.names_map.get(key, key)
        try:
            val = self.mainfile_obj.extractfile(name)
        except Exception:
            val = None

        self._results[key] = val
