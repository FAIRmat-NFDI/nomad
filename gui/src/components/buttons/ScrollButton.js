// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React, { useCallback, useContext } from 'react'
import PropTypes from 'prop-types'
import { IconButton } from '@material-ui/core'
import { ScrollContext } from '../nav/Navigation'

/**
 * Button used for manually scrolling the current page.
 */
export default function ScrollButton({scrollAmount, relative, instant, onClick, children, ...other}) {
  const scrollContext = useContext(ScrollContext)

  // Handle click action
  const handleClick = useCallback(() => {
    const container = scrollContext.scrollParentRef.current
    const options = {
      top: scrollAmount,
      behavior: instant ? 'instant' : 'smooth'
    }
    relative
      ? container.scrollBy(options)
      : container.scrollTo(options)
    onClick && onClick()
  }, [scrollContext, scrollAmount, instant, relative, onClick])

  return <IconButton
    onClick={handleClick}
    {...other}
  >
    {children}
  </IconButton>
}

ScrollButton.propTypes = {
  /* Defines the scroll amount. */
  scrollAmount: PropTypes.number.isRequired,
  /* Whether the scrollAmount is relative to current position. If false,
   * scrollAmount is absolute. */
  relative: PropTypes.bool,
  /* Use to disable smoothing. */
  instant: PropTypes.bool,
  /* Callback function for clicks. */
  onClick: PropTypes.func,
  children: PropTypes.node
}
