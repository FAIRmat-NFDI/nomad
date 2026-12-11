// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import PropTypes from 'prop-types'
import clsx from 'clsx'
import { Typography, makeStyles } from '@material-ui/core'

/**
 * Indicates that no input options are available with the current query
 * settings.
 */
const useStyles = makeStyles(theme => ({
  root: {
    fontStyle: 'italic',
    color: theme.palette.text.disabled
  }
}))
export default function InputUnavailable({className}) {
  const styles = useStyles()
  return <Typography className={clsx(className, styles.root)}>
    No options available with current query.
  </Typography>
}

InputUnavailable.propTypes = {
  className: PropTypes.string
}
