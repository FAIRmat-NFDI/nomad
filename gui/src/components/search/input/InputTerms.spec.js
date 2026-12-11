// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React, { useMemo } from 'react'
import { waitFor, within } from '@testing-library/dom'
import { render, screen } from '../../conftest.spec'
import { expectInputItem } from '../conftest.spec'
import { SearchContextRaw } from '../SearchContext'
import { Filter } from '../Filter'
import { isNumber } from 'lodash'
import InputTerms from './InputTerms'
import userEvent from '@testing-library/user-event'

// Use a mocked SearchContext where the data returned by useAgg is changed
// dynamically by each test
let mockAggData
const mockSetFilter = jest.fn()
const mockUseMemo = useMemo
jest.mock('../SearchContext', () => ({
    ...jest.requireActual('../SearchContext'),
    useSearchContext: () => ({
      ...jest.requireActual('../SearchContext').useSearchContext(),
      useAgg: (quantity, visible, id, config) => {
        const response = mockUseMemo(() => {
          return visible
            ? { data: mockAggData.slice(0, config.size) }
            : undefined
        }, [])
        return response
      },
      useFilterState: jest.fn((quantity) => {
        const response = mockUseMemo(() => {
          return [undefined, mockSetFilter]
        }, [])
        return response
      })
    })
}))

describe('test options', () => {
  test.each([
    [
      'show all options for enum by default',
      [
        {value: 'A', nested_count: 6},
        {value: 'B', nested_count: 5},
        {value: 'C', nested_count: 4}
      ],
      {options: undefined},
      new Filter(undefined, {quantity: 'test', options: {A: {label: 'A'}, B: {label: 'B'}}}),
      [{label: 'A'}, {label: 'B'}]
    ],
    [
      'show 5 options for str by default',
      [
        {value: 'A', nested_count: 6},
        {value: 'B', nested_count: 5},
        {value: 'C', nested_count: 4},
        {value: 'D', nested_count: 3},
        {value: 'E', nested_count: 2},
        {value: 'F', nested_count: 1}
      ],
      {options: undefined},
      new Filter(undefined, {quantity: 'test'}),
      [{label: 'A'}, {label: 'B'}, {label: 'C'}, {label: 'D'}, {label: 'E'}]
    ],
    [
      'bool options',
      [
        {value: true, nested_count: 6},
        {value: false, nested_count: 6}
      ],
      {options: undefined},
      new Filter(undefined, {quantity: 'test'}),
      [{label: 'true'}, {label: 'false'}]
    ],
    [
      'no options',
      [{value: 'A', nested_count: 6}],
      {options: 0},
      new Filter(undefined, {quantity: 'test'}),
      []
    ],
    [
      'limited options',
      [
        {value: 'A', nested_count: 6},
        {value: 'B', nested_count: 5},
        {value: 'C', nested_count: 4}
      ],
      {options: 2},
      new Filter(undefined, {quantity: 'test'}),
      [{label: 'A'}, {label: 'B'}]
    ],
    [
      'custom options, str',
      [],
      {options: {B: {label: 'B'}}},
      new Filter(undefined, {quantity: 'test'}),
      [{label: 'B'}]
    ]
  ])('%s', async (name, aggData, config, filter, expected) => {
    mockAggData = aggData
    renderInputTerms(config, filter)

    // Wait for possible placeholder to disappear
    await waitFor(() => expect(screen.queryByTestId(`input-terms-placeholder`)).toBe(null))

    // Check that each expected item appears
    expect(screen.queryAllByRole('checkbox').length).toBe(expected.length)
    for (const item of expected) {
      expectInputItem(item)
    }

    // When getting options dynamically, test that the "show more" button is
    // shown, but "show less" is not shown
    if (isNumber(config.options) && config.options > 0) {
      expect(screen.getByText('Show more')).toBeInTheDocument()
      expect(screen.queryByText('Show less')).not.toBeInTheDocument()
    }
  })
})

describe('test showHeader', () => {
  test.each([
    ['show header', {showHeader: true}],
    ['do not show header', {showHeader: false}]
  ])('%s', async (name, config) => {
    renderInputTerms(config, new Filter(undefined, {quantity: 'test'}))
    if (config.showHeader) {
      expect(screen.getByText('Test')).toBeInTheDocument()
    } else {
      expect(screen.queryByText('Test')).not.toBeInTheDocument()
    }
  })
})

describe('test title', () => {
  test.each([
    ['default title', {}, 'Test'],
    ['custom title', {title: 'Custom title'}, 'Custom title']
  ])('%s', async (name, config, expected) => {
    renderInputTerms(config, new Filter(undefined, {quantity: 'test'}))
    expect(screen.getByText(expected)).toBeInTheDocument()
  })
})

describe('test showStatistics', () => {
  beforeAll(() => { mockAggData = [{value: 'A', nested_count: 6}] })
  test.each([
    ['show statistics', {showStatistics: true}],
    ['do not show statistics', {showStatistics: false}]
  ])('%s', async (name, config) => {
    renderInputTerms(config, new Filter(undefined, {quantity: 'test'}))
    const option = screen.queryByText('6')
    const scaling = screen.queryByText('linear')
    if (config.showStatistics) {
      expect(option).toBeInTheDocument()
      expect(scaling).toBeInTheDocument()
    } else {
      expect(option).not.toBeInTheDocument()
      expect(scaling).not.toBeInTheDocument()
    }
  })
})

describe('test showInput', () => {
  test.each([
    ['show input', {showInput: true}],
    ['do not show input', {showInput: false}]
  ])('%s', async (name, config) => {
    renderInputTerms(config, new Filter(undefined, {quantity: 'test'}))
    if (config.showInput) {
      expect(screen.getByPlaceholderText('Type here')).toBeInTheDocument()
    } else {
      expect(screen.queryByPlaceholderText('Type here')).not.toBeInTheDocument()
    }
  })
})

test.each('test item selection', async () => {
  mockAggData = [{value: 'A', nested_count: 6}]
  renderInputTerms({}, new Filter(undefined, {quantity: 'test'}))

  // Wait for possible placeholder to disappear
  await waitFor(() => expect(screen.queryByTestId(`input-terms-placeholder`)).toBe(null))

  // Select one item
  const checkbox = queryByInputItemName('A')
  await userEvent.click(checkbox)

  // Check that the setFilter function is called once with the correct argument
  expect(mockSetFilter.mock.calls).toHaveLength(1)
  const argument = mockSetFilter.mock.calls[0][0]
  const expectedArgument = new Set(['A'])
  expect(argument.size === expectedArgument.size).toBe(true)
  expect([...argument].every((x) => expectedArgument.has(x))).toBe(true)
})

// Helper function for rendering
function renderInputTerms(config, filter) {
  const searchQuantities = {test: filter}
  render(
    <SearchContextRaw
      resource="entries"
      id='entries'
      initialSearchQuantities={searchQuantities}
    >
      <InputTerms visible searchQuantity={filter.quantity} {...config}/>
    </SearchContextRaw>
  )
}

/**
 * Finds the checkbox corresponding to an InputItem with the given value.
 * @param {string} name The option value that is displayed
 * @returns {element} The checkbox input HTML element.
 */
function queryByInputItemName(option, root = screen) {
  const inputLabel = root.queryByText(option)
  const inputCheckbox = inputLabel && within(inputLabel.closest('label')).getByRole('checkbox')
  return inputCheckbox
}
