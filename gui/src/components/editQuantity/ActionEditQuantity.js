// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React, {useCallback} from 'react'
import {
  Button,
  Tooltip
} from '@material-ui/core'
import PropTypes from 'prop-types'
import {getFieldProps} from './StringEditQuantity'
import {getDisplayLabel} from "../../utils"
import {useErrors } from '../errors'
import {useEntryStore } from '../entry/EntryContext'
import {useRecoilValue} from "recoil"
import {configState} from "../archive/ArchiveBrowser"

export const ActionEditQuantity = React.memo(function ButtonEditQuantity(props) {
  const {quantityDef, value, onChange, ...otherProps} = props
  const fieldProps = getFieldProps(quantityDef)
  const {saveArchive} = useEntryStore()
  const {raiseError} = useErrors()
  const config = useRecoilValue(configState)
  const label = getDisplayLabel(quantityDef, true, config?.showMeta)

  const handleClick = useCallback(() => {
    onChange?.(true)
    saveArchive().catch(raiseError)
  }, [onChange, saveArchive, raiseError])

  return <Tooltip title={fieldProps.helpDescription}>
    <Button
      variant="outlined"
      disabled={value}
      onClick={handleClick}
      color="primary"
      {...otherProps}
    >{label}</Button>
  </Tooltip>
})
ActionEditQuantity.propTypes = {
  quantityDef: PropTypes.object.isRequired,
  value: PropTypes.bool,
  onChange: PropTypes.func
}
