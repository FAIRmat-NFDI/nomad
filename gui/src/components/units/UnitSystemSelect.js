// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React, { useCallback } from 'react'
import {FormControlLabel, RadioGroup, Radio} from '@material-ui/core'
import PropTypes from 'prop-types'
import {useUnitContext} from './UnitContext'

/**
 * Controls the unit system in the current unit context.
 */
const UnitSystemSelect = React.memo(({onChange}) => {
  const {unitSystems, selected, setSelected} = useUnitContext()

  const handleSystemChange = useCallback((event) => {
    setSelected(event.target.value)
    onChange && onChange(event)
  }, [onChange, setSelected])

  return <RadioGroup value={selected} onChange={handleSystemChange}>
    {Object.entries(unitSystems).map(([key, system]) =>
      <FormControlLabel key={key} value={key} control={<Radio />} label={system.label} />
    )}
  </RadioGroup>
})
UnitSystemSelect.propTypes = {
  onChange: PropTypes.func,
  disabled: PropTypes.bool
}

export default UnitSystemSelect
