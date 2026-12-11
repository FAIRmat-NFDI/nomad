# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

from nomad import infrastructure
from nomad.app.v1.models import MetadataPagination
from nomad.config import config
from nomad.search import search

config.elastic.host = 'localhost'
config.elastic.port = 19202
config.elastic.entries_index = 'fairdi_nomad_prod_v0_8'

infrastructure.setup_elastic()

for entry in search(
    pagination=MetadataPagination(page_size=1000), query=dict(authors='Emre Ahmetcik')
).data:
    print('entry_id', entry['entry_id'])
