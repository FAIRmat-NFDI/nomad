// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React, {useState} from 'react'
import { renderNoAPI, screen } from '../conftest.spec'
import userEvent from '@testing-library/user-event'
import { UnitInput } from './UnitInput'
import { unitMap } from './UnitContext'

// Find a constant and a regular unit from the test data
const constantEntry = Object.entries(unitMap).find(([, unit]) => unit.constant)
const regularEntry = Object.entries(unitMap).find(([, unit]) => !unit.constant && unit.dimension)

// UnitInput uses controlled inputValue via InputText, so we need a stateful
// wrapper that feeds typed text back as the value prop.
const StatefulUnitInput = (props) => {
  const [value, setValue] = useState('')
  return <UnitInput {...props} value={value} onChange={setValue} />
}

test('regular unit appears as a dropdown option when typed', async () => {
  renderNoAPI(<StatefulUnitInput disableGroup />)
  const input = screen.getByRole('textbox')
  await userEvent.type(input, regularEntry[0])
  const options = await screen.findAllByRole('option')
  expect(options.length).toBeGreaterThan(0)
})

test('constant does not appear as a dropdown option when typed', async () => {
  renderNoAPI(<StatefulUnitInput disableGroup />)
  const input = screen.getByRole('textbox')
  await userEvent.type(input, constantEntry[0])
  expect(screen.queryByText(constantEntry[1].label, {exact: false})).not.toBeInTheDocument()
})
