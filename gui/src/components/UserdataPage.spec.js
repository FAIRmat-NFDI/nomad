// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import { render, startAPI, closeAPI } from './conftest.spec'
import { expectMenu, expectSearchResults } from './search/conftest.spec'
import { defaultApp } from '../defaultApp'
import UserDatapage from './UserdataPage'
import { minutes } from '../setupTests'

test('renders user data search page correctly', async () => {
  await startAPI('tests.states.search.search', 'tests/data/search/userdatapage', 'test', 'password')
  render(<UserDatapage />)

  await expectMenu(defaultApp.menu)
  await expectSearchResults(defaultApp.columns)
  closeAPI()
}, 5 * minutes)
