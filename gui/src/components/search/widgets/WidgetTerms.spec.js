// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import { startAPI, closeAPI } from '../../conftest.spec'
import { renderSearchEntry, expectWidgetTerms } from '../conftest.spec'
import { WidgetTerms } from './WidgetTerms'

// Resize-detector size is adjusted so that 3 items can fit.
jest.mock('react-resize-detector', () => {
  return {useResizeDetector: () => {
    return {height: 120, ref: undefined}
  }}
})

describe('initial state is loaded correctly', () => {
  beforeAll(async () => {
    await startAPI('tests.states.search.search', 'tests/data/search/widgetterms')
  })
  afterAll(() => closeAPI())

  test.each([
    [
      'show all',
      'results.method.simulation.program_name',
      ['VASP', 'exciting'],
      'all'
    ],
    [
      'show n first',
      'results.method.simulation.dft.xc_functional_names',
      ['GGA_C_PBE_SOL', 'GGA_X_PBE_SOL', 'LDA_C_PZ'],
      'top'
    ],
    [
      'show only item',
      'results.method.simulation.dft.xc_functional_type',
      ['not processed'],
      'single'
    ],
    [
      'no results',
      'results.material.compound_type',
      [],
      undefined
    ]
  ])('%s', async (name, search_quantity, items, prompt) => {
    const widget = {
      id: '0',
      scale: 'linear',
      search_quantity: search_quantity
    }
    renderSearchEntry(<WidgetTerms {...widget} />)
    await expectWidgetTerms(widget, false, items, prompt)
  })
})
