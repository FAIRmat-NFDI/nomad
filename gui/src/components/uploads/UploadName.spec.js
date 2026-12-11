// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import { screen, renderNoAPI } from '../conftest.spec'
import UploadName from './UploadName'
import userEvent from '@testing-library/user-event'
import { fireEvent } from '@testing-library/react'

describe('test name rendering', function() {
  test.each([
    ['undefined', undefined],
    ['null', null],
    ['empty string', ''],
    ['valid string', 'My Upload Name']
  ])('%s', async (name, uploadName) => {
      renderNoAPI(<UploadName upload_name={uploadName}/>)
      expect(screen.getByText(uploadName || 'unnamed upload')).toBeInTheDocument()
    }
  )
})

describe('test editing', function() {
  test.each([
    ['empty value', undefined, ''],
    ['empty string', '', ''],
    ['valid string', 'New Upload Name', 'New Upload Name'],
    ['test value trimming', ' New Name with Whitespaces  ', 'New Name with Whitespaces']
  ])('%s', async (name, input, expected) => {
      const onChange = jest.fn()
      renderNoAPI(<UploadName onChange={onChange}/>)

      // Press edit button
      const editButton = screen.getByRole('button')
      await userEvent.click(editButton)

      // Change value
      const inputField = screen.getByRole('textbox')
      await fireEvent.change(inputField, { target: { value: input } })

      // Press save button
      const saveButton = screen.getByRole('button')
      await userEvent.click(saveButton)

      // Expect the callback to be triggered with correct value
      expect(onChange).toHaveBeenCalledWith(expected)

      // Expect that the trimmed value is shown when re-entering edit mode
      await userEvent.click(screen.getByRole('button'))
      await screen.findByDisplayValue(expected, {exact: true, normalizer: (value) => value})
    }
  )
})
