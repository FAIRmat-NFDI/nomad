// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import { renderNoAPI } from '../conftest.spec'
import { expectPagination } from './conftest.spec'
import Pagination from './Pagination'

test.each([
  ['buttons hidden', false, false, false],
  ['buttons visible', true, true, false],
  ['loading more', true, false, true]
])('test states: %s', async (id, showMore, showLess, loadingMore) => {
  renderNoAPI(<Pagination
    showMore={showMore}
    showLess={showLess}
    loadingMore={loadingMore}
  />)
  await expectPagination(showMore, showLess, loadingMore)
})
