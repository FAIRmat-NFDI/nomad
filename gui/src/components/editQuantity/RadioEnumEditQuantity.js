// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React, {useCallback} from 'react'
import {
  FormControlLabel,
  FormControl,
  FormLabel, RadioGroup, Radio
} from '@material-ui/core'
import PropTypes from 'prop-types'
import {getFieldProps, WithHelp} from './StringEditQuantity'
import {getDisplayLabel} from "../../utils"
import {useRecoilValue} from "recoil"
import {configState} from "../archive/ArchiveBrowser"

export const RadioEnumEditQuantity = React.memo((props) => {
  const {quantityDef, value, onChange, ...otherProps} = props
  const fieldProps = getFieldProps(quantityDef)
  const config = useRecoilValue(configState)
  const label = getDisplayLabel(quantityDef, true, config?.showMeta)

  const handleChange = useCallback((value) => {
    if (onChange) {
      onChange(value === '' ? undefined : value)
    }
  }, [onChange])

  return (
    <WithHelp {...fieldProps} label={label}>
      <FormControl>
        <FormLabel>{label}</FormLabel>
        <RadioGroup row>
          {quantityDef.type?.type_data.map(item => (
            <FormControlLabel
              value={item} key={item}
              control={(
                <Radio
                  checked={value === item}
                  onClick={() => handleChange(item)}
                  {...otherProps}
                />
              )}
              label={item}
            />))}
        </RadioGroup>
      </FormControl>
    </WithHelp>
  )
})
RadioEnumEditQuantity.propTypes = {
  quantityDef: PropTypes.object.isRequired,
  value: PropTypes.string,
  onChange: PropTypes.func
}
