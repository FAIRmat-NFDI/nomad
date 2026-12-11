// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import { renderNoAPI, screen } from '../conftest.spec'
import { fireEvent } from '@testing-library/react'
import { DateTimeEditQuantity } from './DateTimeEditQuantity'

const changeValue = async (input, newValue) => {
  await fireEvent.change(input, { target: { value: newValue } })
  await fireEvent.keyDown(input, {key: 'Enter', code: 'Enter'})
}

const handleChange = jest.fn(value => {})
const quantityDef = {
  name: 'name',
  description: `This is **MARKDOWN** help text.`
}

test('initial value is displayed correctly', async () => {
  renderNoAPI(<DateTimeEditQuantity
    quantityDef={quantityDef}
    onChange={handleChange}
    value='1970-01-01T15:00:00.000Z'
  />)
  screen.getByDisplayValue('01/01/1970 16:00')
})

test('nil value should not display anything', async () => {
  renderNoAPI(<DateTimeEditQuantity
    quantityDef={quantityDef}
    onChange={handleChange}
  />)
  const input = screen.getByRole('textbox')
  expect(input.value).toBe('')
})

test('internal change updates time correctly and triggers callback', async () => {
  renderNoAPI(<DateTimeEditQuantity
    quantityDef={quantityDef}
    onChange={handleChange}
  />)
  const input = screen.getByRole('textbox')
  await changeValue(input, '01/01/1970 17:00')
  screen.getByDisplayValue('01/01/1970 17:00')
  expect(handleChange.mock.calls).toHaveLength(1)
  expect(handleChange.mock.calls[0][0]).toBe('1970-01-01T16:00:00.000Z')
})

test('external change (without internal change) updates time correctly', async () => {
  const {rerender} = renderNoAPI(<DateTimeEditQuantity
    quantityDef={quantityDef}
    onChange={handleChange}
  />)
  rerender(<DateTimeEditQuantity
    quantityDef={quantityDef}
    onChange={handleChange}
    value='1970-01-01T16:00:00.000Z'
  />)
  screen.getByDisplayValue('01/01/1970 17:00')
})
