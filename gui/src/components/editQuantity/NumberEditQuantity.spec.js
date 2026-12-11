// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import {render, screen} from '../conftest.spec'
import {within} from '@testing-library/dom'
import {fireEvent, waitFor} from '@testing-library/react'
import {NumberEditQuantity} from './NumberEditQuantity'

const changeValue = (input, newValue) => {
  fireEvent.change(input, { target: { value: newValue } })
  fireEvent.keyDown(input, {key: 'Enter', code: 'Enter'})
}

const handleChange = jest.fn(value => {})

describe('Test numberEditQuantity', () => {
  it('functionality', async () => {
    render(<NumberEditQuantity
      quantityDef={{
        name: 'name',
        description: `This is **MARKDOWN** help text.`,
        type: {type_kind: 'python', type_data: 'int'}
      }}
      onChange={handleChange}
      value={10}
    />)
    const numberFieldValue = screen.queryByTestId('number-edit-quantity-value')
    const numberFieldValueInput = within(numberFieldValue).getByRole('textbox')
    await waitFor(() => expect(numberFieldValueInput.value).toEqual('10'))

    await changeValue(numberFieldValueInput, '5')
    await changeValue(numberFieldValueInput, '0')
    await changeValue(numberFieldValueInput, '')

    await waitFor(() => expect(handleChange.mock.calls).toHaveLength(3))
    await waitFor(() => expect(handleChange.mock.calls[0][0]).toBe(5))
    await waitFor(() => expect(handleChange.mock.calls[1][0]).toBe(0))
    await waitFor(() => expect(handleChange.mock.calls[2][0]).toBe(undefined))
  })

  test.each([
    ['no display unit, defaults to units system defaults', 'm', undefined, undefined, '100000000000'],
    ['with display unit', 'm', 'mm', undefined, '10000'],
    ['complex unit with no display unit', 'm**2 / second**2', undefined, undefined, '1e-9'],
    ['complex unit with display unit', 'm**2 / second**2', 'Å**2 / fs**2', undefined, '1e-9'],
    ['deprecated display unit in eln annotation', 'm', undefined, 'mm', '10000']
  ])('%s', async (name, unit, displayUnit, elnUnit, expected) => {
    render(
      <NumberEditQuantity
        quantityDef={{
          name: 'name',
          m_def: 'nomad.metainfo.metainfo.Quantity',
          unit: unit,
          type: {type_kind: 'python', type_data: 'int'},
          m_annotations: {
            display: displayUnit && [{
              unit: displayUnit
            }],
            eln: elnUnit && [{
              defaultDisplayUnit: elnUnit
            }]
          }
        }}
        value={10}
      />
    )
    const numberFieldValue = screen.queryByTestId('number-edit-quantity-value')
    const numberFieldValueInput = within(numberFieldValue).getByRole('textbox')
    await waitFor(() => expect(numberFieldValueInput.value).toEqual(expected))
  })
})
