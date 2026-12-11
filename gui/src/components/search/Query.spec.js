// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import { defaultApp } from '../../defaultApp'
import { render, screen } from '../conftest.spec'
import QueryChips from './Query'
import { SearchContext } from './SearchContext'

test.each([
  ['integer', 'results.material.n_elements', 12, 'N elements', '12'],
  ['string', 'results.material.symmetry.crystal_system', 'cubic', 'Crystal system', 'cubic'],
  ['float', 'results.properties.electronic.band_gap.value', '12.3 eV', 'Value', '12.3 eV'],
  ['datetime', 'upload_create_time', 0, 'Upload create time', '01/01/1970'],
  ['boolean', 'results.properties.electronic.dos_electronic.spin_polarized', 'false', 'Spin-polarized', 'false']
])('%s', async (name, quantity, input, title, output) => {
  render(
    <SearchContext
        resource={defaultApp.resource}
        initialPagination={defaultApp.pagination}
        initialColumns={defaultApp.columns}
        initialRows={defaultApp.rows}
        initialMenu={defaultApp?.menu}
        initialFiltersLocked={defaultApp.filters_locked}
        initialDashboard={defaultApp?.dashboard}
        initialFilterValues={{[quantity]: input}}
        initialSearchSyntaxes={defaultApp?.search_syntaxes}
    >
      <QueryChips/>
    </SearchContext>
  )
  expect(screen.getByText(title, {exact: false})).toBeInTheDocument()
  expect(screen.getByText(output)).toBeInTheDocument()
})
