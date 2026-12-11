// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import { screen, render } from '../conftest.spec'
import DeleteUploadsButton from './DeleteUploadsButton'
import userEvent from '@testing-library/user-event'

describe('test deleting different types of uploads', function() {
  test.each([
    [
      'single upload',
      'Delete selected upload',
      'Are you sure you want to delete the selected upload?',
      [{upload_id: 'a'}]
    ],
    [
      'multiple uploads',
      'Delete selected uploads',
      'You have selected 2 uploads. Are you sure you want to delete the selected uploads?',
      [{upload_id: 'a'}, {upload_id: 'b'}]
    ],
    [
      'upload with reviewer',
      'Delete selected upload',
      'The upload you are about to delete has been shared with at least one coauthor or reviewer. Are you sure you want to delete the selected upload?',
      [{upload_id: 'a', reviewers: [{user_id: 'b'}]}]
    ],
    [
      'upload with coauthor',
      'Delete selected upload',
      'The upload you are about to delete has been shared with at least one coauthor or reviewer. Are you sure you want to delete the selected upload?',
      [{upload_id: 'a', coauthors: [{user_id: 'b'}]}]
    ]
  ])('%s', async (name, tooltip, dialogText, uploads) => {
      const callback = jest.fn()
      render(<DeleteUploadsButton uploads={uploads} onConfirm={callback}/>)

      // Try clicking the button
      const button = screen.getByTooltip(tooltip)
      await userEvent.click(button)

      // See if text is correct
      expect(screen.getByText(dialogText)).toBeInTheDocument()

      // See that confirmation works
      const confirmButton = screen.getByText('Delete')
      expect(callback).not.toHaveBeenCalled()
      await userEvent.click(confirmButton)
      expect(callback).toHaveBeenCalled()
    }
  )
})
