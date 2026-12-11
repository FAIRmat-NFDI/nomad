// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import PropTypes from 'prop-types'
import { routes } from '../nav/Routes'
import MenuBarRoute from '../nav/MenuBarRoute'
import SearchIcon from '@material-ui/icons/Search'

const UploadSearchMenu = React.memo(({
  uploadId
}) => {
  const filteredMenus = routes.filter((menu) => menu.menu === 'Explore')
  if (filteredMenus.length !== 1) {
    return null
  }
  const menu = filteredMenus[0]
    return (
      <MenuBarRoute
        menu={menu}
        label={'Search in this upload'}
        initialFilters={{upload_id: uploadId}}>
        <SearchIcon/>
      </MenuBarRoute>
    )
})

UploadSearchMenu.propTypes = {
  uploadId: PropTypes.string.isRequired
}

export default UploadSearchMenu
