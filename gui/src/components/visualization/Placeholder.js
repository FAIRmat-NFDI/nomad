// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React, { useMemo } from 'react'
import { isArray } from 'lodash'
import { makeStyles, useTheme } from '@material-ui/core/styles'
import { Skeleton } from '@material-ui/lab'
import PropTypes from 'prop-types'
import clsx from 'clsx'

/**
 * Component that is used as a placeholder while loading data. Implemented as a
 * simple wrapper around the MUI Skeleton component.
 *
 * Override the 'placeholder' CSS-class to control the size of the placeholder
 * with respect to the root component.
 */

const useStyles = makeStyles(theme => ({
  root: {
    width: '100%',
    height: '100%',
    position: 'relative'
  },
  skeleton: {
    width: '100%',
    height: '100%'
  }
}))
const Placeholder = React.memo(({
  className,
  classes,
  'data-testid':
  testID,
  margin
}) => {
  const styles = useStyles({classes: classes})
  const theme = useTheme()
  const margins = useMemo(() => {
    let marginTop, marginRight, marginBottom, marginLeft
    if (isArray(margin)) {
      marginTop = margin[0]
      marginRight = margin[1]
      marginBottom = margin[2]
      marginLeft = margin[3]
    } else {
      marginTop = margin
      marginRight = margin
      marginBottom = margin
      marginLeft = margin
    }
    return {
      position: 'absolute',
      top: theme.spacing(marginTop),
      left: theme.spacing(marginLeft),
      right: theme.spacing(marginRight),
      bottom: theme.spacing(marginBottom)
    }
  }, [theme, margin])

  return <div className={clsx(className, styles.root)} data-testid={testID}>
    <div style={margins}>
      <Skeleton variant='rect' className={styles.skeleton}/>
    </div>
  </div>
})

Placeholder.propTypes = {
  className: PropTypes.string,
  classes: PropTypes.object,
  /**
   * Margin with respect to the parent in theme spacing units.
   */
  margin: PropTypes.oneOfType([PropTypes.number, PropTypes.arrayOf(PropTypes.number)]),
  'data-testid': PropTypes.string
}

Placeholder.defaultProps = {
  margin: [0, 1, 0, 1]
}

export default Placeholder
