// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import { render, screen } from '../conftest.spec'
import { withSearchQuantities } from './FilterRegistry'

const TestComponent = withSearchQuantities(({initialSearchQuantities}) => {
  return Object.keys(initialSearchQuantities).map((filter) => <div key={filter}>{filter}</div>)
})

test.each([
  ['nomad default', {}, ['mainfile'], []],
  ['nomad include', {include: ['mainfile']}, ['mainfile'], []],
  ['nomad exclude', {exclude: ['mainfile']}, [], ['mainfile']]
])('%s', async (name, config, include, exclude) => {
  render(<TestComponent initialSearchQuantities={config}/>)
  for (const filter of include) {
    expect(await screen.findByText(filter, {exact: true})).toBeInTheDocument()
  }
  for (const filter of exclude) {
    await expect(screen.findByText(filter, {exact: true})).rejects.toThrow()
  }
})
