// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import { MenuBar } from './MenuBar'
import { routes } from './Routes'
import MenuBarRoute from './MenuBarRoute'

const MainMenu = React.memo(() => {
   return <MenuBar>{routes.map((menu) => <MenuBarRoute key={menu.path} label={menu.menu} menu={menu} />)}</MenuBar>
})

export default MainMenu
