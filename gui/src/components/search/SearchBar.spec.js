// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import { defaultApp } from '../../defaultApp'
import { render, screen, within } from '../conftest.spec'
import userEvent from '@testing-library/user-event'
import { SearchContext } from './SearchContext'
import SearchBar from './SearchBar'
import { SearchSuggestion, SuggestionType } from './SearchSuggestion'

describe('searchbar queries', function() {
  test.each([
    ['equality', 'results.material.n_elements = 1', 'equality'],
    ['existence', 'results.material.n_elements = *', 'existence'],
    ['range, -gt', 'results.material.n_elements > 0', 'range'],
    ['range, -gte', 'results.material.n_elements >= 0', 'range'],
    ['range, -lt', 'results.material.n_elements < 0', 'range'],
    ['range, -lte', 'results.material.n_elements <= 0', 'range'],
    ['range, gt-', '0 > results.material.n_elements', 'range'],
    ['range, gte-', '0 >= results.material.n_elements', 'range'],
    ['range, lt-', '0 < results.material.n_elements', 'range'],
    ['range, lte', '0 <= results.material.n_elements', 'range'],
    ['range, lt-lt', '0 < results.material.n_elements < 1', 'range'],
    ['range, lte-lt', '0 <= results.material.n_elements < 1', 'range'],
    ['range, lt-lte', '0 < results.material.n_elements <= 1', 'range'],
    ['range, lte-lte', '0 <= results.material.n_elements <= 1', 'range'],
    ['range, gt-gt', '0 > results.material.n_elements > 1', 'range'],
    ['range, gte-gt', '0 >= results.material.n_elements > 1', 'range'],
    ['range, gt-gte', '0 > results.material.n_elements >= 1', 'range'],
    ['range, gte-gte', '0 >= results.material.n_elements >= 1', 'range'],
    ['quantity with unit, no query unit', '0 >= results.properties.electronic.band_structure_electronic.band_gap.value >= 1', 'range'],
    ['quantity with unit, with query unit', '0 eV >= results.properties.electronic.band_structure_electronic.band_gap.value >= 1 eV', 'range']
  ])('%s', async (name, input, type) => {
    render(
      <SearchContext
          resource={defaultApp.resource}
          initialPagination={defaultApp.pagination}
          initialColumns={defaultApp.columns}
          initialRows={defaultApp.rows}
          initialMenu={defaultApp?.menu}
          initialFiltersLocked={defaultApp.filters_locked}
          initialDashboard={defaultApp?.dashboard}
          initialSearchSyntaxes={defaultApp?.search_syntaxes}
      >
        <SearchBar />
      </SearchContext>
    )
    const textInput = screen.getByRole('textbox')
    await userEvent.type(textInput, input)
    expect(screen.getByRole('textbox')).toHaveValue(input)
    await userEvent.keyboard('{enter}')
    expect(screen.getByRole('textbox')).toHaveValue('')
  })
})

const suggestionsInitial = [
  new SearchSuggestion({input: 'old', type: SuggestionType.Freetext, history: true}),
  new SearchSuggestion({input: 'older', type: SuggestionType.Freetext, history: true}),
  new SearchSuggestion({input: 'oldest', type: SuggestionType.Freetext, history: true})
]
describe('suggestions: history', function() {
  beforeAll(() => {
    window.localStorage.removeItem('nomad-searchcontext-entries')
    window.localStorage.setItem(
      'nomad-searchcontext-entries',
      JSON.stringify(suggestionsInitial)
    )
  })
  afterAll(() => {
    window.localStorage.removeItem('nomad-searchcontext-entries')
  })
  test('initial suggestions are shown in correct order upon focus', async () => {
    render(
      <SearchContext
          resource={defaultApp.resource}
          initialPagination={defaultApp.pagination}
          initialColumns={defaultApp.columns}
          initialRows={defaultApp.rows}
          initialMenu={defaultApp?.menu}
          initialFiltersLocked={defaultApp.filters_locked}
          initialDashboard={defaultApp?.dashboard}
          initialSearchSyntaxes={defaultApp?.search_syntaxes}
          id={defaultApp?.path}
      >
        <SearchBar />
      </SearchContext>
    )
    const textInput = screen.getByRole('textbox')
    await userEvent.click(textInput)
    const options = screen.getAllByRole('option')
    expect(options.length).toBe(3)
    expect(options[0]).toHaveTextContent('old')
    expect(options[1]).toHaveTextContent('older')
    expect(options[2]).toHaveTextContent('oldest')
  })
  test('options are filtered according to input', async () => {
    render(
      <SearchContext
          resource={defaultApp.resource}
          initialPagination={defaultApp.pagination}
          initialColumns={defaultApp.columns}
          initialRows={defaultApp.rows}
          initialMenu={defaultApp?.menu}
          initialFiltersLocked={defaultApp.filters_locked}
          initialDashboard={defaultApp?.dashboard}
          initialSearchSyntaxes={defaultApp?.search_syntaxes}
          id={defaultApp?.path}
      >
        <SearchBar />
      </SearchContext>
    )
    const textInput = screen.getByRole('textbox')
    await userEvent.type(textInput, 'olde')
    const options = screen.getAllByRole('option')
    expect(options.length).toBe(2)
    expect(options[0]).toHaveTextContent('older')
    expect(options[1]).toHaveTextContent('oldest')
  })
  test('clicking delete icon removes option from list', async () => {
    render(
      <SearchContext
          resource={defaultApp.resource}
          initialPagination={defaultApp.pagination}
          initialColumns={defaultApp.columns}
          initialRows={defaultApp.rows}
          initialMenu={defaultApp?.menu}
          initialFiltersLocked={defaultApp.filters_locked}
          initialDashboard={defaultApp?.dashboard}
          initialSearchSyntaxes={defaultApp?.search_syntaxes}
          id={defaultApp?.path}
      >
        <SearchBar />
      </SearchContext>
    )
    const textInput = screen.getByRole('textbox')
    await userEvent.click(textInput)
    const options = screen.getAllByRole('option')
    await userEvent.hover(options[0])
    const removeButton = within(options[0]).getByTooltip('Remove from search history')
    await userEvent.click(removeButton)
    const optionsNew = screen.getAllByRole('option')
    expect(optionsNew.length).toBe(2)
    expect(optionsNew[0]).toHaveTextContent('older')
    expect(optionsNew[1]).toHaveTextContent('oldest')
  })
})
