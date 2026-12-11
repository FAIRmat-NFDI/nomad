// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React, {useCallback} from 'react'
import PropTypes from 'prop-types'
import AutoComplete from '@material-ui/lab/Autocomplete'
import {getFieldProps, TextFieldWithHelp} from './StringEditQuantity'
import {getDisplayLabel} from "../../utils"
import {useRecoilValue} from "recoil"
import {configState} from "../archive/ArchiveBrowser"

export const AutocompleteEditQuantity = React.memo((props) => {
  const {quantityDef, value, onChange, ...otherProps} = props
  const config = useRecoilValue(configState)
  const label = getDisplayLabel(quantityDef, true, config?.showMeta)

  const handleChange = useCallback((event, value) => {
    value = value || event.target.value
    if (onChange) {
      onChange((value === null || value === '') ? undefined : value)
    }
  }, [onChange])

  return <AutoComplete
    options={quantityDef.type.type_data}
    onChange={handleChange}
    ListboxProps={{style: {maxHeight: '150px'}}}
    value={value || null}
    renderInput={params => (
      <TextFieldWithHelp
        {...params}
        variant='filled' size='small' fullWidth
        {...getFieldProps(quantityDef)}
        {...otherProps}
        label={label}
      />
    )}
  />
})
AutocompleteEditQuantity.propTypes = {
  quantityDef: PropTypes.object.isRequired,
  value: PropTypes.string,
  onChange: PropTypes.func
}
