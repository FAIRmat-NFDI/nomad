// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import { renderHook, act } from '@testing-library/react-hooks'
import { WrapperSearch } from './conftest.spec'
import { useSearchContext, SearchContextRaw } from './SearchContext'
import { Quantity } from '../units/Quantity'
import { isEqualWith } from 'lodash'
import { Filter } from '../search/Filter'
import { SearchSuggestion, SuggestionType } from './SearchSuggestion'
import { WrapperDefault } from '../conftest.spec'

/**
 * Can be used to wrap the test in a specific search context.
 */
const Wrapper = (props) => {
  return <WrapperDefault>
    <SearchContextRaw
      resource="entries"
      id='entries'
      {...props}
    ></SearchContextRaw>
  </WrapperDefault>
}

describe('parseQuery', function() {
  test.each([
    ['unit not specified', 'results.material.topology.cell.a', '1', new Quantity(1, 'angstrom'), undefined],
    ['unit specified', 'results.material.topology.cell.a', '1 m', new Quantity(1, 'meter'), undefined],
    ['cannot parse number', 'results.material.topology.cell.a', 'a', undefined, 'Could not parse the number a'],
    ['filter hat accepts multiple values is wrapped in set', 'results.material.material_id', 'abcd', new Set(['abcd']), undefined],
    ['filter that does not accept multiple values is not wrapped in set', 'visibility', 'public', 'public', undefined],
    ['object with gte operator', 'results.material.topology.cell.a', {gte: '1'}, {gte: new Quantity(1, 'angstrom')}, undefined],
    ['object with lte operator', 'results.material.topology.cell.a', {lte: '5'}, {lte: new Quantity(5, 'angstrom')}, undefined],
    ['object with gt operator', 'results.material.topology.cell.a', {gt: '2'}, {gt: new Quantity(2, 'angstrom')}, undefined],
    ['object with lt operator', 'results.material.topology.cell.a', {lt: '3'}, {lt: new Quantity(3, 'angstrom')}, undefined],
    ['object with gte and lte operators (range)', 'results.material.topology.cell.a', {gte: '1', lte: '5'}, {gte: new Quantity(1, 'angstrom'), lte: new Quantity(5, 'angstrom')}, undefined],
    ['object with gt and lt operators (exclusive range)', 'results.material.topology.cell.a', {gt: '1', lt: '5'}, {gt: new Quantity(1, 'angstrom'), lt: new Quantity(5, 'angstrom')}, undefined],
    ['object with gte and lte operators with unit', 'results.material.topology.cell.a', {gte: '1 m', lte: '5 m'}, {gte: new Quantity(1, 'meter'), lte: new Quantity(5, 'meter')}, undefined],
    ['object with gte operator with invalid number', 'results.material.topology.cell.a', {gte: 'a'}, undefined, 'Could not parse the number a']
  ])('%s', async (name, quantity, input, output, error) => {
    const { result: resultUseSearchContext } = renderHook(() => useSearchContext(), { wrapper: WrapperSearch })
    const { result: resultUseParseQuery } = renderHook(() => resultUseSearchContext.current.useParseQuery(), {})
    const parseQuery = resultUseParseQuery.current
    if (!error) {
      function customizer(a, b) {
        if (a instanceof Quantity) {
          return a.equal(b)
        }
      }
      expect(isEqualWith(parseQuery(quantity, input), output, customizer)).toBe(true)
    } else {
      expect(() => parseQuery(quantity, input)).toThrow(error)
    }
    }
  )
})

const suggestionsInitial = [
  new SearchSuggestion({input: 'old', type: SuggestionType.Freetext})
]
describe('suggestions', function() {
  beforeAll(() => {
    window.localStorage.setItem(
      'nomad-searchcontext-entries',
      JSON.stringify(suggestionsInitial)
    )
  })
  afterAll(() => {
    window.localStorage.removeItem('nomad-searchcontext-entries')
  })
  test('load initial suggestions from localStorage', async () => {
    const { result: resultUseSearchContext } = renderHook(() => useSearchContext(), { wrapper: WrapperSearch })
    const { result: resultUseSearchSuggestions } = renderHook(() => resultUseSearchContext.current.useSearchSuggestions(''), { wrapper: WrapperSearch })
    const suggestions = resultUseSearchSuggestions.current
    expect(suggestions).toHaveLength(suggestionsInitial.length)
    suggestions.forEach((value, index) => {
      expect(value.key === suggestionsInitial[index].key)
    })
  })
  test('save new suggestion to localStorage', async () => {
    const { result: resultUseSearchContext } = renderHook(() => useSearchContext(), { wrapper: WrapperSearch })
    const { result: resultusePushSearchSuggestion } = renderHook(() => resultUseSearchContext.current.usePushSearchSuggestion(), { wrapper: WrapperSearch })
    const pushSearchSuggestion = resultusePushSearchSuggestion.current
    const newSuggestion = new SearchSuggestion({input: 'new', type: SuggestionType.Freetext})
    act(() => {
      pushSearchSuggestion(newSuggestion)
    })
    const suggestions = JSON.parse(window.localStorage.getItem('nomad-searchcontext-entries')).map(x => new SearchSuggestion(x))
    expect(suggestions).toHaveLength(suggestionsInitial.length + 1)
    expect(suggestions[0].key).toBe(newSuggestion.key)
  })
})

describe('reading query from URL', function() {
  test.each([
    ['no query parameters', '', {}],
    ['query parameter', '?upload_id=testing', {upload_id: new Set(['testing'])}],
    ['query parameter with keycloak iss', '?upload_id=testing#iss=https://nomad-lab.eu/fairdi/keycloak/auth/realms/fairdi_nomad_prod', {upload_id: new Set(['testing'])}],
    ['query parameter with keycloak error', '?upload_id=testing#error=login_required', {upload_id: new Set(['testing'])}],
    ['query parameter with keycloak state', '?upload_id=testing#state=here is a state', {upload_id: new Set(['testing'])}]
  ])('%s', async (name, params, expected_query) => {
    // Set window.location.href
    // eslint-disable-next-line no-global-assign
    window = Object.create(window)
    const url = "http://testing.com" + params
    Object.defineProperty(window, 'location', {
      value: {href: url},
      writable: true
    })

    // Call hooks to check that query is correctly read
    const { result: resultUseSearchContext } = renderHook(() => useSearchContext(), { wrapper: WrapperSearch })
    const { result: resultUseQuery } = renderHook(() => resultUseSearchContext.current.useQuery(), { wrapper: WrapperDefault})
    const query = resultUseQuery.current
    expect(query).toMatchObject(expected_query)
  })
})

describe('test that final column information is generated correctly', function() {
  test.each([
    ['default unit, default label', {}, new Filter({name: 'test_filter'}, {group: 'test', unit: 'joule'}), 'Test filter (eV)'],
    ['custom label, default unit', {title: 'Testing'}, new Filter(undefined, {group: 'test', unit: 'joule'}), 'Testing (eV)'],
    ['default label, custom unit', {}, new Filter({name: 'test_filter'}, {group: 'test', unit: 'joule'}), 'Test filter (eV)'],
    ['custom label, custom unit', {title: 'Testing', unit: 'Ha'}, new Filter(undefined, {group: 'test', unit: 'joule'}), 'Testing (Ha)']
  ])('%s', async (name, column, filter, label) => {
    const search_quantity = 'test_filter'
    const { result: resultUseSearchContext } = renderHook(() => useSearchContext(), { wrapper: (props) => <Wrapper
      initialSearchQuantities={{[search_quantity]: filter}}
      initialColumns={[{search_quantity, ...column}]}
      {...props}
    />})
    const columns = resultUseSearchContext.current.columns
    for (const column of columns) {
      if (column.search_quantity === search_quantity) {
        expect(column.label).toBe(label)
      }
    }
    }
  )
})
