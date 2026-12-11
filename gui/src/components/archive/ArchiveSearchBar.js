// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React, { useCallback, useState } from 'react'
import PropTypes from 'prop-types'
import clsx from 'clsx'
import { Paper, Tooltip, IconButton } from '@material-ui/core'
import SearchIcon from '@material-ui/icons/Search'
import { useStyles } from '../search/SearchBar'
import { InputMetainfoControlled } from '../search/input/InputMetainfo'

/**
 * This component shows a search bar with autocomplete functionality.
 */
const ArchiveSearchBar = React.memo(({options, group, onChange, className}) => {
  const [value, setValue] = useState(null)
  const styles = useStyles()

  const handleSelect = useCallback((key) => {
    const obj = options[key]
    setValue(obj?.primary)
    onChange && onChange(obj.url)
  }, [options, onChange])

  const handleAccept = useCallback((key) => {
    const obj = options[key]
    if (obj && onChange) onChange(obj.url)
  }, [options, onChange])

  return <Paper className={clsx(className, styles.root)}>
    <InputMetainfoControlled
      value={value}
      onChange={setValue}
      onSelect={handleSelect}
      onAccept={handleAccept}
      options={options}
      group={group}
      TextFieldProps={{
        variant: "outlined",
        placeholder: "Type your keyword here",
        size: "medium"
      }}
      InputProps={{
        classes: {
          notchedOutline: styles.notchedOutline
        },
        startAdornment: <Tooltip title="Add filter">
          <IconButton className={styles.iconButton} onClick={() => handleAccept(value)} aria-label="search">
            <SearchIcon />
          </IconButton>
        </Tooltip>
      }}
    />
  </Paper>
})

ArchiveSearchBar.propTypes = {
  options: PropTypes.objectOf(PropTypes.shape({
    primary: PropTypes.string,
    secondary: PropTypes.string,
    group: PropTypes.string,
    key: PropTypes.string,
    url: PropTypes.string
  })),
  group: PropTypes.bool,
  onChange: PropTypes.func,
  className: PropTypes.string
}

export default ArchiveSearchBar
