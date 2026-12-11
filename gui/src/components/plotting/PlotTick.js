// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import clsx from 'clsx'
import { makeStyles } from '@material-ui/core/styles'
import PropTypes from 'prop-types'

/**
 * Tick used in plots.
 */
const usePlotTickStyles = makeStyles(theme => ({
  root: {
    backgroundColor: theme.palette.grey[500]
  }
}))
const PlotTick = React.memo(({
  length,
  thickness,
  orientation,
  className,
  classes,
  'data-testid': testID
}) => {
  const styles = usePlotTickStyles(classes)
  return <div
    className={clsx(className, styles.root)}
    style={orientation === 'vertical'
      ? {width: length, height: thickness}
      : {width: thickness, height: length}
    }
    data-testid={testID}
  />
})

PlotTick.propTypes = {
  length: PropTypes.number,
  thickness: PropTypes.number,
  orientation: PropTypes.oneOf(['horizontal', 'vertical']),
  className: PropTypes.string,
  classes: PropTypes.object,
  'data-testid': PropTypes.string
}

PlotTick.defaultProps = {
  length: 6,
  thickness: 1
}

export default PlotTick
