// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React, { useState, useEffect, useCallback, useRef } from 'react'
import PropTypes from 'prop-types'
import {useUnitContext} from './UnitContext'
import UnitInput from './UnitInput'

/**
 * Controls the unit for the specified dimension in the current unit context.
 */
const UnitDimensionSelect = React.memo(({label, dimension, onChange, disabled}) => {
  const {units, setUnits} = useUnitContext()
  const [error, setError] = useState()
  const unit = units?.[dimension]
  const disabledFinal = disabled || unit?.locked
  const labelFinal = label || dimension
  const oldValue = useRef(unit?.definition)
  const [inputValue, setInputValue] = useState(unit?.definition)

  // React to changes in units
  useEffect(() => {
    setError(undefined)
    setInputValue(unit?.definition)
  }, [unit, dimension])

  const handleAccept = useCallback((unitString, unit) => {
    setUnits(old => {
      const newUnits = {
        ...old,
        [dimension]: {...old[dimension], definition: unitString}
      }
      return newUnits
    })
    onChange?.(unit)
    oldValue.current = unitString
  }, [dimension, onChange, setUnits])

  const handleSelect = useCallback((unitString, unit) => {
    handleAccept(unit.label(), unit)
  }, [handleAccept])

  const handleChange = useCallback((value) => {
    oldValue.current = value
    setInputValue(value)
  }, [])

  return (unit && dimension !== 'dimensionless')
    ? <UnitInput
      value={inputValue}
      label={labelFinal}
      onChange={handleChange}
      onAccept={handleAccept}
      onSelect={handleSelect}
      onError={setError}
      dimension={dimension}
      error={error}
      disabled={disabledFinal}
      disableGroup
    />
    : null
})
UnitDimensionSelect.propTypes = {
  value: PropTypes.string,
  label: PropTypes.string,
  dimension: PropTypes.string,
  onChange: PropTypes.func,
  disabled: PropTypes.bool
}

export default UnitDimensionSelect
