// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import PropTypes from 'prop-types'
import { IconButton } from '@material-ui/core'
import { MaterialButton } from '../nav/Routes'
import DetailsIcon from '@material-ui/icons/ArrowForward'

export const MaterialRowActions = React.memo(({data, ...rest}) => {
  return <MaterialButton materialId={data.material_id} {...rest} component={IconButton}>
    <DetailsIcon/>
  </MaterialButton>
})

MaterialRowActions.propTypes = {
  data: PropTypes.object.isRequired
}
