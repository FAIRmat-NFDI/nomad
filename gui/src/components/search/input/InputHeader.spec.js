// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import { renderSearchEntry, expectInputHeader } from '../conftest.spec'
import InputHeader from './InputHeader'

test('initial state is loaded correctly', async () => {
  const quantity = 'results.material.n_elements'
  renderSearchEntry(<InputHeader quantity={quantity}/>)
  await expectInputHeader(quantity)
})
