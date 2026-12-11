// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React, { useCallback, useEffect, useState } from 'react'
import PropTypes from 'prop-types'
import { makeStyles, Typography, Button, TextField } from '@material-ui/core'
import EditIcon from '@material-ui/icons/Edit'
import WithButton from '../utils/WithButton'

/**
 * Displays the upload name and controls for updating it.
 */
const useStyles = makeStyles(theme => ({
  row: {
    display: 'flex',
    alignItems: 'center',
    '& :not(:first-child)': {
      marginLeft: theme.spacing(2)
    }
  }
}))

export const UploadName = React.memo(({upload_name, onChange}) => {
  const [edit, setEdit] = useState(false)
  const [value, setValue] = useState()
  const styles = useStyles()

  // Any changes to the upload name through the prop override the shown value.
  useEffect(() => {
    setValue(upload_name)
  }, [upload_name])

  // The upload name is trimmed, and an untouched input field is considered as
  // an empty string. Currently the only way to unset upload name is to post an
  // empty string, posting 'undefined' gives an error.
  const handleSave = useCallback(() => {
    setEdit(false)
    const trimmedValue = value?.trim() || ''
    onChange && onChange(trimmedValue)
    setValue(trimmedValue)
  }, [onChange, value])

  const handleEdit = useCallback(() => {
    setEdit(true)
  }, [])

  const handleChange = useCallback((event) => {
    setValue(event.target.value)
  }, [])

  return edit
    ? <div className={styles.row}>
        <TextField value={value || ""} onChange={handleChange} fullWidth/>
        <Button size="small" variant="contained" onClick={handleSave}>save</Button>
      </div>
    : <WithButton size="small" icon={<EditIcon/>} onClick={handleEdit}>
        <Typography variant="h6">
          {value || <i>unnamed upload</i>}
        </Typography>
      </WithButton>
})
UploadName.propTypes = {
  upload_name: PropTypes.string,
  onChange: PropTypes.func
}

export default UploadName
