// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import 'regenerator-runtime/runtime'
import { within } from '@testing-library/react'
import { render, screen } from '../conftest.spec'
import MainMenu from './MainMenu'
import { routes } from './Routes'

describe('<MainMenu />', () => {
  it('renders menu items for all nav paths', async () => {
    render(<MainMenu/>)
    for (const key of Object.keys(routes)) {
      const route = routes[key]
      if (route.menu) {
        const menu = await screen.findByTestId(route.menu)
        expect(menu).toBeInTheDocument()
        if (route.routes) {
          for (const subRoute of route.routes) {
            if (subRoute.menu) {
              const item = await within(menu).findByTestId(subRoute.menu)
              expect(item).toBeInTheDocument()
            }
          }
        }
      }
    }
  })
})
