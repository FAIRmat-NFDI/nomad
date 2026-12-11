// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import { render, screen } from './conftest.spec'
import {CodeList} from './About'

test('list of codes renders correctly', async () => {
  render(<CodeList />)
  // Check that the list of parsers is printed correctly within the correct categories.
  // This list should be updated if new codes are added or the code names are updated.
  // This test value is hardcoded so that any unintentional changes to the code names and
  // categories can be avoided.
  const list = /Atomistic codes: VASP/
  expect(screen.getByTestId('code-list')).toHaveTextContent(list)
})
