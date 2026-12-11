// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import userEvent from '@testing-library/user-event'
import { screen } from '../../conftest.spec'
import { renderSearchEntry } from '../conftest.spec'
import { WidgetScatterPlotEdit } from './WidgetScatterPlotEdit'

describe('test edit dialog error messages', () => {
  test.each([
    ['missing x', {x: {search_quantity: 'results.material.n_elements'}}, 'Please specify a value.'],
    ['missing y', {y: {search_quantity: 'results.material.n_elements'}}, 'Please specify a value.'],
    ['unavailable x', {x: {search_quantity: 'results.material.not_a_quantity'}}, 'The quantity "results.material.not_a_quantity" is not available.'],
    ['unavailable y', {y: {search_quantity: 'results.material.not_a_quantity'}}, 'The quantity "results.material.not_a_quantity" is not available.'],
    ['unavailable color', {markers: {color: {search_quantity: 'results.material.not_a_quantity'}}}, 'The quantity "results.material.not_a_quantity" is not available.'],
    ['invalid jmespath x', {x: {search_quantity: 'results.material.n_elements[*'}}, 'Invalid JMESPath query, please check your syntax.'],
    ['invalid jmespath y', {y: {search_quantity: 'results.material.n_elements[*'}}, 'Invalid JMESPath query, please check your syntax.'],
    ['invalid jmespath color', {markers: {color: {search_quantity: 'results.material.n_elements[*'}}}, 'Invalid JMESPath query, please check your syntax.'],
    ['no jmespath for repeating x', {x: {search_quantity: 'results.material.topology.cell.a'}}, 'The quantity "results.material.topology.cell.a" is contained in at least one repeatable section. Please use JMESPath syntax to select one or more target sections.'],
    ['no jmespath for repeating y', {y: {search_quantity: 'results.material.topology.cell.a'}}, 'The quantity "results.material.topology.cell.a" is contained in at least one repeatable section. Please use JMESPath syntax to select one or more target sections.'],
    ['no jmespath for repeating color', {markers: {color: {search_quantity: 'results.material.topology.cell.a'}}}, 'The quantity "results.material.topology.cell.a" is contained in at least one repeatable section. Please use JMESPath syntax to select one or more target sections.'],
    ['invalid x unit', {x: {search_quantity: 'results.material.topology[0].cell.a', unit: 'nounit'}}, 'Unit "nounit" not found.'],
    ['invalid y unit', {y: {search_quantity: 'results.material.topology[0].cell.a', unit: 'nounit'}}, 'Unit "nounit" not found.'],
    ['invalid color unit', {markers: {color: {search_quantity: 'results.material.topology[0].cell.a', unit: 'nounit'}}}, 'Unit "nounit" not found.'],
    ['incompatible x unit', {x: {search_quantity: 'results.material.topology[0].cell.a', unit: 'joule'}}, 'Unit "joule" is incompatible with dimension "length".'],
    ['incompatible y unit', {y: {search_quantity: 'results.material.topology[0].cell.a', unit: 'joule'}}, 'Unit "joule" is incompatible with dimension "length".'],
    ['incompatible color unit', {markers: {color: {search_quantity: 'results.material.topology[0].cell.a', unit: 'joule'}}}, 'Unit "joule" is incompatible with dimension "length".']
  ])('%s', async (name, config, error) => {
    const finalConfig = {
      id: '0',
      editing: true,
      ...config
    }
    renderSearchEntry(<WidgetScatterPlotEdit widget={finalConfig} />)
    const button = screen.getByText('Done')
    await userEvent.click(button)
    screen.getByText(error)
  })
})
