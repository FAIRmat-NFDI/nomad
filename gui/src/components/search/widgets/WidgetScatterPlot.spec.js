// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React, { useMemo } from 'react'
import { screen } from '../../conftest.spec'
import { expectWidgetScatterPlot, renderSearchEntry } from '../conftest.spec'
import { WidgetScatterPlot } from './WidgetScatterPlot'

// Mock the resize observer that defines the widget size
jest.mock('react-resize-detector', () => {
  return {useResizeDetector: () => {
    return {height: 400, width: 400, ref: undefined}
  }}
})

// Mock the useHits hook that returns the plotted data. Note that the useHits
// hook needs to memo things to prevent rendering loops.
const mockUseMemo = useMemo
jest.mock('../SearchContext', () => ({
    ...jest.requireActual('../SearchContext'),
    useSearchContext: () => ({
      ...jest.requireActual('../SearchContext').useSearchContext(),
      useHits: (id, required, pagination, callback) => {
        const response = mockUseMemo(() => {
          callback()
          return [
            {
              entry_id: 0,
              entry_create_time: '2024-04-18T09:00:00.000000+00:00',
              results: {
                material: {n_elements: 1, elements: ['Si'], chemical_formula_hill: 'Si2'},
                properties: {
                  electronic: {band_gap: [{value: 0}, {value: 1}]},
                  catalytic: {
                    reaction: {
                      reaction_conditions: {temperature: [0, 1, 2]},
                      reactants: [
                        {name: 'CO2', conversion: [0, 1, 2]},
                        {name: 'NO2', conversion: [3, 4, 5]}
                      ]
                    }
                  }
                }
              }
            },
            {
              entry_id: 1,
              entry_create_time: '2024-04-18T10:00:00.000000+00:00',
              results: {
                material: {n_elements: 1, elements: ['C', 'O'], chemical_formula_hill: 'CO2'},
                properties: {
                  electronic: {band_gap: [{value: 0}, {value: 1}]},
                  catalytic: {
                    reaction: {
                      reaction_conditions: {temperature: [0, 1, 2]},
                      reactants: [
                        {name: 'H2O', conversion: [0, 1, 2]},
                        {name: 'O2', conversion: [3, 4, 5]}
                      ]
                    }
                  }
                }
              }
            }
          ]
        }, [])
        return response
      }
    })
}))

describe('test different combinations of x/y/color produced with JMESPath', () => {
  test.each([
    ['scalar quantity', 'results.material.n_elements', 'results.material.n_elements', 'results.material.n_elements'],
    ['datetime', 'entry_create_time', 'entry_create_time', 'entry_id'],
    ['index expression', 'results.properties.electronic.band_gap[0].value', 'results.properties.electronic.band_gap[0].value', 'results.properties.electronic.band_gap[0].value'],
    ['slicing', 'results.properties.electronic.band_gap[1:2].value', 'results.properties.electronic.band_gap[1:2].value', 'results.properties.electronic.band_gap[1:2].value'],
    ['function min', 'min(results.properties.electronic.band_gap[*].value)', 'min(results.properties.electronic.band_gap[*].value)', 'min(results.properties.electronic.band_gap[*].value)'],
    ['function map with expression', 'map(&value, results.properties.electronic.band_gap[*])', 'map(&value, results.properties.electronic.band_gap[*])', 'map(&value, results.properties.electronic.band_gap[*])'],
    ['filter projection', "results.material.topology[?label=='original'].cell.a", "results.material.topology[?label=='original'].cell.a", "results.material.topology[?label=='original'].cell.a"],
    ['1D array vs 2D array vs 1D color', 'results.properties.catalytic.reaction.reaction_conditions.temperature', 'results.properties.catalytic.reaction.reactants[*].conversion', 'results.properties.catalytic.reaction.reactants[*].name']
  ])('%s', async (name, x, y, color) => {
    const config = {
      id: '0',
      scale: 'linear',
      x: {search_quantity: x},
      y: {search_quantity: y},
      markers: {color: {search_quantity: color}}
    }
    renderSearchEntry(<WidgetScatterPlot {...config} />)
    await expectWidgetScatterPlot(config, false)
  })
})

describe('test custom axis titles', () => {
  test.each([
    ['x, no unit', {x: {title: 'My Title', search_quantity: 'results.material.n_elements'}}, 'My Title'],
    ['y, no unit', {y: {title: 'My Title', search_quantity: 'results.material.n_elements'}}, 'My Title'],
    ['color, no unit', {markers: {color: {title: 'My Title', search_quantity: 'results.material.n_elements'}}}, 'My Title'],
    ['x, with unit', {x: {title: 'My Title', search_quantity: 'results.properties.geometry_optimization.final_energy_difference'}}, 'My Title (eV)'],
    ['y, with unit', {y: {title: 'My Title', search_quantity: 'results.properties.geometry_optimization.final_energy_difference'}}, 'My Title (eV)'],
    ['color, with unit', {markers: {color: {title: 'My Title', search_quantity: 'results.properties.geometry_optimization.final_energy_difference'}}}, 'My Title (eV)']
  ])('%s', async (name, config, title) => {
    const configFinal = {
      id: '0',
      scale: 'linear',
      x: {search_quantity: 'results.material.n_elements'},
      y: {search_quantity: 'results.material.n_elements'},
      markers: {color: {search_quantity: 'results.material.n_elements'}},
      ...config
    }
    renderSearchEntry(<WidgetScatterPlot {...configFinal} />)
    screen.getByText(title)
  })
})

describe('test custom axis units', () => {
  test.each([
    ['x', {x: {unit: 'Ha', search_quantity: 'results.properties.geometry_optimization.final_energy_difference'}}, 'Final energy difference (Ha)'],
    ['y', {y: {unit: 'Ha', search_quantity: 'results.properties.geometry_optimization.final_energy_difference'}}, 'Final energy difference (Ha)'],
    ['color', {markers: {color: {unit: 'Ha', search_quantity: 'results.properties.geometry_optimization.final_energy_difference'}}}, 'Final energy difference (Ha)']
  ])('%s', async (name, config, title) => {
    const configFinal = {
      id: '0',
      scale: 'linear',
      x: {search_quantity: 'results.material.n_elements'},
      y: {search_quantity: 'results.material.n_elements'},
      markers: {color: {search_quantity: 'results.material.n_elements'}},
      ...config
    }
    renderSearchEntry(<WidgetScatterPlot {...configFinal} />)
    screen.getByText(title)
  })
})

describe('test different colors', () => {
  test.each([
    ['empty markers', undefined, undefined, []],
    ['empty color', {}, undefined, []],
    ['scalar integer', {color: {search_quantity: 'results.material.n_elements'}}, {search_quantity: 'results.material.n_elements'}, []],
    ['scalar float', {color: {search_quantity: 'results.properties.geometry_optimization.final_energy_difference'}}, {search_quantity: 'results.properties.geometry_optimization.final_energy_difference'}, []],
    ['scalar string', {color: {search_quantity: 'results.material.chemical_formula_hill'}}, undefined, ['Si2', 'CO2']],
    ['array string', {color: {search_quantity: 'results.material.elements'}}, undefined, ['Si', 'C, O']]
  ])('%s', async (name, markers, colorTitle, legend) => {
    const config = {
      id: '0',
      scale: 'linear',
      x: {search_quantity: 'results.material.n_elements'},
      y: {search_quantity: 'results.material.n_elements'},
      markers: markers
    }
    renderSearchEntry(<WidgetScatterPlot {...config} />)
    await expectWidgetScatterPlot(config, false, colorTitle, legend)
  })
})

describe('test error messages', () => {
  test.each([
    ['invalid JMESPath', 'results.properties.electronic.band_gap[*.value', 'Invalid JMESPath query, please check your syntax.']
  ])('%s', async (name, axis, message) => {
    const config = {
      id: '0',
      scale: 'linear',
      x: {search_quantity: axis},
      y: {search_quantity: axis},
      markers: {color: {search_quantity: axis}}
    }
    renderSearchEntry(<WidgetScatterPlot {...config} />)
    screen.getByText(message, {exact: false})
  })
})
