// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React, { useCallback, useEffect, useLayoutEffect, useRef, useState } from 'react'
import PropTypes from 'prop-types'

/**
 * Will look at the clientHeight after each render and will keep the minHeight at
 * the maximum observed height. Allows to keep the height of a component more consistent
 * and avoid confusing layout changes.
 */
const KeepMax = React.memo(function KeepMax({children, width, height}) {
  const [heightValue, setHeightValue] = useState(null)
  const [widthValue, setWidthValue] = useState(null)
  const ref = useRef()
  const handleChange = useCallback(() => {
    if (height) {
      // TODO Don't know why the height does not seem to be exact and needs another "20"
      setHeightValue(height => Math.max(height, ref.current.offsetHeight + 20))
    }
    if (width) {
      setWidthValue(width => Math.max(width, ref.current.offsetWidth))
    }
  }, [setHeightValue, setWidthValue, width, height, ref])

  useLayoutEffect(() => {
    handleChange()
  }, [handleChange])

  useEffect(() => {
    const targetElement = ref.current
    targetElement.addEventListener('resize', handleChange)
    return () => {
      targetElement.removeEventListener('resize', handleChange)
    }
  }, [ref, handleChange])

  return <div ref={ref} style={{minHeight: heightValue, minWidth: widthValue}}>{children}</div>
})
KeepMax.propTypes = {
  width: PropTypes.bool,
  height: PropTypes.height,
  children: PropTypes.oneOfType([
    PropTypes.arrayOf(PropTypes.node),
    PropTypes.node
  ])
}

export default KeepMax
