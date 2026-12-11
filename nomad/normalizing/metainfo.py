# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

from nomad.datamodel import EntryArchive
from nomad.datamodel.data import ArchiveSection

from . import Normalizer


class MetainfoNormalizer(Normalizer):
    domain: str | None = None

    def normalize_section(self, archive: EntryArchive, section, logger):
        normalize = None
        try:
            normalize = getattr(section, 'normalize')
        except Exception:
            pass

        if normalize and callable(normalize):
            try:
                normalize(archive, logger)
            except Exception as e:
                logger.error(
                    'could not normalize section',
                    section=section.m_def.name,
                    exc_info=e,
                )

    def normalize(self, archive: EntryArchive, logger=None) -> None:
        if logger is None:
            from nomad import utils

            logger = utils.get_logger(__name__)

        logger = logger.bind(normalizer=self.__class__.__name__)
        self.logger = logger

        def _normalize(section):
            sub_sections = [sub_section for sub_section in section.m_contents()]
            # TODO eln test failing because non-ArchiveSection may be normalization
            sub_sections.sort(
                key=lambda x: x.normalizer_level if isinstance(x, ArchiveSection) else 0
            )
            for sub_section in sub_sections:
                _normalize(sub_section)
            self.normalize_section(archive, section, logger)

        _normalize(archive)
