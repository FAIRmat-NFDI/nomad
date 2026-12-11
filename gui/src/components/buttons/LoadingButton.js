// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import PropTypes from 'prop-types'
import { Button } from '@material-ui/core'

/**
 * Button that has a loading status and cannot be used while loading.
 */
export default function LoadingButton({loading, children, ...buttonProps}) {
  buttonProps.disabled = buttonProps.disabled || loading
  return <Button {...buttonProps}>
    {children}
  </Button>
}

LoadingButton.propTypes = {
  loading: PropTypes.bool,
  children: PropTypes.node
}
