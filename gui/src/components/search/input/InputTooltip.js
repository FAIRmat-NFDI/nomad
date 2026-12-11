// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import { Tooltip } from '@material-ui/core'
import PropTypes from 'prop-types'

/**
 * The quantity label shown by all filter components.
 */
const InputTooltip = React.memo(({
  unavailable,
  ...rest
}) => {
  let title = rest?.title || ''
  if (unavailable) title = 'No options available with current query.'

  return <Tooltip
    placement="bottom"
    {...rest}
    title={title}
  />
})

InputTooltip.propTypes = {
  unavailable: PropTypes.bool,
  children: PropTypes.node
}

export default InputTooltip
