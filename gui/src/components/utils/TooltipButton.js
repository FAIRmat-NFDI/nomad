// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import PropTypes from 'prop-types'
import { Button, Tooltip } from '@material-ui/core'

/** A button wrapped in a tooltip. All further props are forwarded to the button component. */
const TooltipButton = React.forwardRef(function TooltipButton(props, ref) {
  const {title, component, ...moreProps} = props
  const button = React.createElement(component || Button, {...moreProps, ref: ref})
  return <Tooltip title={title}>
    {button}
  </Tooltip>
})
TooltipButton.propTypes = {
  /** The tooltip title. */
  title: PropTypes.string.isRequired,
  /** The button component. Default is MUI Button. */
  component: PropTypes.elementType,
  children: PropTypes.oneOfType([
    PropTypes.arrayOf(PropTypes.node),
    PropTypes.node
  ])
}

export default TooltipButton
