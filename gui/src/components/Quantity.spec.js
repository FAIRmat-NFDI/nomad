// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import {render} from "./conftest.spec"
import Quantity from './Quantity'

describe('Test boolean quantity', () => {
  test.each([
    [true, 'true'],
    [false, 'false']
  ])('renders %s', (myBoolean, expectedText) => {
    const data = {
      myBoolean: myBoolean
    }
    const quantity = {
      name: 'myBoolean',
      type: { type_data: 'bool' }
    }
    const { getByText } = render(<Quantity quantity={quantity} data={data} />)
    expect(getByText(expectedText)).toBeInTheDocument()
  })
})
