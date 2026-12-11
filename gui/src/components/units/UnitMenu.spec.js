// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import { renderNoAPI, screen } from '../conftest.spec'
import userEvent from '@testing-library/user-event'
import UnitMenu from './UnitMenu'

test('initial state is read correctly from config', async () => {
  renderNoAPI(<UnitMenu />)

  // Correct unit system is selected
  const selection = window.nomadEnv.ui.unit_systems.selected
  const button = screen.getByButtonText("Units")
  await userEvent.click(button)
  const optionSelected = screen.getByLabelText(selection)
  expect(optionSelected).toBeChecked()

  // Dimension is shown
  screen.getByDisplayValue('Activity')

  // Unit is shown
  const selectedUnit = window.nomadEnv.ui.unit_systems.options[selection].units.activity.definition
  screen.getByDisplayValue(selectedUnit)
})
