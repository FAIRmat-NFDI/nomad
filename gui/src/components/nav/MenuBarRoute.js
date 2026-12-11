// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import { isEmpty } from 'lodash'
import React from 'react'
import PropTypes from 'prop-types'
import { Divider } from '@material-ui/core'
import { MenuBarItem, MenuBarList, MenuBarMenu } from './MenuBar'

const MenuBarRoute = React.memo(({
  menu,
  label,
  initialFilters,
  children
}) => {
    let filters = initialFilters && Object.entries(initialFilters).length > 0 && Object.entries(initialFilters).map(x => x.join('=')).join('&')
    filters = filters ? `?${filters}` : ''
    if (!menu.menu) return null
    // Gather all categories for the items in this menu
    const categories = {}
    menu.routes
      .filter(item => item.category)
      .forEach(item => {
        if (!categories[item.category]) categories[item.category] = []
        categories[item.category].push(item)
      })

    // Items without a category are laid out linearly
    let content
    if (isEmpty(categories)) {
      content = menu.routes.filter(route => route.menu).map((itemRoute, i) => (
        <MenuBarItem
          key={i} label={itemRoute.menu} tooltip={itemRoute.tooltip}
          route={itemRoute.path && `/${menu.path}/${itemRoute.path}${filters}`}
          href={itemRoute.href}
        />
      ))
    // Categorized items are laid out in columns
    } else {
      content = Object.entries(categories).map(([category, values], index) => {
          return <div key={category}>
            {index ? <Divider style={{marginBottom: 8}}/> : null}
            <MenuBarList header={category}>
              {values.map(item => (
                <MenuBarItem
                  key={item.path} label={item.menu} tooltip={item.tooltip}
                  route={item.path && `/${menu.path}/${item.path}${filters}`}
                  href={item.href}
                />
              ))}
            </MenuBarList>
          </div>
        })
    }

  return <MenuBarMenu key={menu.path} label={label} route={'/' + menu.path} icon={children}>
        {content}
      </MenuBarMenu>
})

MenuBarRoute.propTypes = {
  menu: PropTypes.object.isRequired,
  label: PropTypes.string.isRequired,
  // The 'initialFilters' property is optional and should be a object representing
  // the initial set of filters for the menu. For ex, it could be set to '{upload_id:abc}'
  // to preselect items based on the 'upload_id' parameter with the value 'abc'
  initialFilters: PropTypes.object,
  children: PropTypes.node
}

export default MenuBarRoute
