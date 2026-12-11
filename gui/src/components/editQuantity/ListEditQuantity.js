// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React, {useCallback, useState} from 'react'
import PropTypes from 'prop-types'
import {Box, makeStyles} from '@material-ui/core'
import {configState, FoldableList} from '../archive/ArchiveBrowser'
import grey from "@material-ui/core/colors/grey"
import {getDisplayLabel} from "../../utils"
import {useRecoilValue} from "recoil"

const useListEditQuantityStyles = makeStyles(theme => ({
  root: {
    margin: `0 -${theme.spacing(1)}px`,
    padding: `0 ${theme.spacing(1)}px`,
    width: '100%',
    display: 'flex',
    flexDirection: 'row',
    wrap: 'nowrap',
    alignItems: 'center'
  },
  title: {
    flexGrow: 1,
    color: grey[600],
    textDecoration: 'none',
    margin: `0 -${theme.spacing(1)}px`,
    whiteSpace: 'nowrap',
    display: 'flex',
    fontWeight: 'bold'
  },
  selected: {
    whiteSpace: 'nowrap'
  },
  unSelected: {
    '&:hover': {
      backgroundColor: grey[300]
    }
  },
  actions: {}
}))

const ListEditQuantity = React.memo(function ListEditQuantity({value, onChange, component, quantityDef, ...props}) {
  const classes = useListEditQuantityStyles()
  const [open, setOpen] = useState(true)
  const fixedLength = Number(quantityDef.shape?.[0])
  const hasFixedLength = !isNaN(fixedLength)
  const config = useRecoilValue(configState)
  const label = getDisplayLabel(quantityDef, true, config?.showMeta)

  let renderValue
  if (hasFixedLength) {
    renderValue = (value && [...value]) || Array(fixedLength).fill(undefined)
  } else {
    renderValue = (value && [...value]) || []
    renderValue.push(undefined)
  }

  const handleChange = useCallback((item, index) => {
    if (onChange) {
      let newValue = Array.isArray(item) ? [
        ...(renderValue.slice(0, index)),
        ...item,
        ...(renderValue.slice(index + 1))
      ] : [
        ...(renderValue.slice(0, index)),
        item,
        ...(renderValue.slice(index + 1))
      ]

      if (!hasFixedLength) {
        newValue = newValue.filter(value => value !== undefined && value !== null && value !== '')
      } else {
        for (let i = newValue.length - 1; i >= fixedLength; i--) {
          newValue = newValue.slice(0, i)
        }
      }
      onChange(newValue)
    }
  }, [onChange, renderValue, fixedLength, hasFixedLength])

  const handleClick = useCallback(() => {
    setOpen(open => !open)
  }, [])

  return <Box marginTop={1} marginBottom={1}>
    <FoldableList
      label={label}
      className={classes}
      open={open}
      onClick={handleClick}
      nTop={10}
      nBottom={0}
      pageSize={10}
    >
      {renderValue.map((item, index) => (
        <Box marginTop={1} marginLeft={2} marginRight={2} key={index}>{React.createElement(component, {
          value: item,
          onChange: value => handleChange(value, index),
          quantityDef: quantityDef,
          index: index,
          ...props
        })}</Box>
      ))}
    </FoldableList>
  </Box>
})
ListEditQuantity.propTypes = {
  quantityDef: PropTypes.object.isRequired,
  value: PropTypes.array,
  onChange: PropTypes.func,
  component: PropTypes.elementType.isRequired
}

export default ListEditQuantity
