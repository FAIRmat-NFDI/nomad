// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React, { useMemo } from 'react'
import { render, screen } from '../../conftest.spec'
import { Filter } from '../Filter'
import InputPeriodicTable from './InputPeriodicTable'
import userEvent from '@testing-library/user-event'
import { useSearchContext, SearchContextRaw } from '../SearchContext'

// We set an initial mock for the SearchContext module
const mockSetFilter = jest.fn()
jest.mock('../SearchContext', () => ({
    ...jest.requireActual('../SearchContext'),
    useSearchContext: jest.fn()
}))

describe('', () => {
  // Provide a default implementation for the search context mock
  beforeEach(() => {
    useSearchContext.mockImplementation(() => ({
        ...jest.requireActual('../SearchContext').useSearchContext(),
        useAgg: (quantity, visible, id, config) => {
          return useMemo(() => {
            return visible
              ? {data: [{value: 'H', count: 123}]}
              : undefined
          }, [visible])
        },
        useFilterState: (quantity) => {
          const response = useMemo(() => {
            return [undefined, mockSetFilter]
          }, [])
          return response
        }
    }))
  })

  describe('test showHeader', () => {
    test.each([
      ['show header', {showHeader: true}],
      ['do not show header', {showHeader: false}]
    ])('%s', async (name, config) => {
      renderPeriodicTable(config, new Filter(undefined, {quantity: 'test'}))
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
      renderPeriodicTable(config, new Filter(undefined, {quantity: 'test'}))
      expect(screen.getByText(expected)).toBeInTheDocument()
    })
  })

  describe('test showStatistics', () => {
    test.each([
      ['show statistics', {showStatistics: true}],
      ['do not show statistics', {showStatistics: false}]
    ])('%s', async (name, config) => {
      renderPeriodicTable(config, new Filter(undefined, {quantity: 'test'}))

      const option = screen.queryAllByText('123')
      const scaling = screen.queryByText('linear')
      if (config.showStatistics) {
        expect(option).toHaveLength(1)
        expect(scaling).toBeInTheDocument()
      } else {
        expect(option).toHaveLength(0)
        expect(scaling).not.toBeInTheDocument()
      }
    })
  })

  describe('test selection', () => {
    test.each([
      ['show statistics', {showStatistics: true}],
      ['do not show statistics', {showStatistics: false}]
    ])('%s', async (name, config) => {
      renderPeriodicTable(config, new Filter(undefined, {quantity: 'test'}))

      // Click on hydrogen
      const cButton = screen.getByTestId('Hydrogen')
      await userEvent.click(cButton)

      // setFilter is called
      expect(mockSetFilter.mock.calls).toHaveLength(1)
      const argument = mockSetFilter.mock.calls[0][0]()
      const expectedArgument = new Set(['H'])
      expect(argument.size === expectedArgument.size).toBe(true)
      expect([...argument].every((x) => expectedArgument.has(x))).toBe(true)
    })
  })
})

// Helper function for rendering
function renderPeriodicTable(config, filter) {
  const searchQuantities = {test: filter}
  render(
    <SearchContextRaw
      resource="entries"
      id='entries'
      initialSearchQuantities={searchQuantities}
    >
      <InputPeriodicTable visible searchQuantity={filter.quantity} {...config}/>
    </SearchContextRaw>
  )
}
