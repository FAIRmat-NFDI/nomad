// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React, { useCallback, useMemo, useRef } from 'react'
import PropTypes from 'prop-types'
import { Box, makeStyles } from '@material-ui/core'
import { useEntryStore } from '../entry/EntryContext'
import { extend } from 'lodash'
import ListEditQuantity from '../editQuantity/ListEditQuantity'
import InputConfig from '../search/input/InputConfig'
import { editQuantityComponents } from '../editQuantity/EditQuantity'
import { QuantityMDef, quantityUsesFullStorage } from './metainfo'
import {getAllVisibleProperties} from './ArchiveBrowser'
import {QuantityRow, QuantityTable} from '../Quantity'
import {PropertyPreview} from '../entry/properties/SectionCard'

const PropertyEditor = React.memo(function PropertyEditor({quantityDef, value, onChange}) {
  const editAnnotations = quantityDef.m_annotations?.eln || []
  const editAnnotation = editAnnotations[0] || {}
  const {component, props, ...moreProps} = editAnnotation
  const editComponent = component && editQuantityComponents[component]

  const handleChange = useCallback((value) => {
    if (quantityUsesFullStorage(quantityDef)) {
      value = {
        [quantityDef.name]: {m_value: value}
      }
    }
    onChange(value)
  }, [onChange, quantityDef])

  if (!editComponent) {
    return null
  }

  value = value === undefined ? quantityDef.default : value
  if (typeof value === 'object' && quantityUsesFullStorage(quantityDef)) {
    value = value?.[quantityDef.name]?.m_value
  }

  const editComponentProps = {
    quantityDef: quantityDef,
    value: value === undefined ? quantityDef.default : value,
    onChange: handleChange,
    ...moreProps,
    ...(props || {})
  }

  const shape = quantityDef.shape || []
  if (shape.length === 0) {
    return <Box data-testid={"editable-quantity-editor"}>
      {React.createElement(editComponent, editComponentProps)}
    </Box>
  } else if (shape.length === 1) {
    return <Box data-testid={"editable-quantity-editor"}>
      <ListEditQuantity
        component={editComponent}
        {...editComponentProps}
      />
    </Box>
  } else {
    console.log('Unsupported quantity shape ', shape)
    return null
  }
})
PropertyEditor.propTypes = {
  quantityDef: PropTypes.object.isRequired,
  value: PropTypes.any,
  onChange: PropTypes.func.isRequired
}

const useSectionEditorStyles = makeStyles(theme => ({
  root: {
    minWidth: 600
  },
  quantityTable: {
    marginBottom: 5
  },
  editor: {
    height: '100%'
  }
}))
const SectionEditor = React.memo(function SectionEditor({sectionDef, section, onChange, showJson}) {
  const classes = useSectionEditorStyles()
  const {handleArchiveChanged} = useEntryStore() || {}
  const rootRef = useRef()

  const handleChange = useCallback((property, value) => {
    if (section[property.name] === value) {
      return
    }
    section[property.name] = value
    if (onChange) {
      onChange(section)
    }
    handleArchiveChanged()
  }, [section, onChange, handleArchiveChanged])

  const handleJsonChange = useCallback((data) => {
    extend(section, data)
    if (onChange) {
      onChange(section)
    }
    handleArchiveChanged()
  }, [handleArchiveChanged, onChange, section])

  const allVisibleProperties = useMemo(() => getAllVisibleProperties(sectionDef), [sectionDef])
  const allVisibleQuantities = useMemo(() => allVisibleProperties.filter(property => property.m_def === QuantityMDef && property.m_annotations?.eln), [allVisibleProperties])

  const jsonData = useMemo(() => {
    if (!showJson) {
      return null
    }
    const jsonData = {}
    allVisibleQuantities
      .filter(property => {
        // TODO this is just a hack to avoid large values, e.g. rich text with images
        const value = section[property.name]
        return !value || typeof value !== 'string' || value.length <= 1e3
      })
      .forEach(property => {
        jsonData[property.name] = section[property.name]
      })
    return jsonData
  }, [showJson, allVisibleQuantities, section])

  return (
    <div className={classes.root} ref={rootRef}>
      {showJson
        ? (
          <Box minHeight={rootRef.current?.clientHeight}>
            <InputConfig data={jsonData} onChange={handleJsonChange} className={classes.editor}/>
          </Box>
        ) : (
          allVisibleQuantities.map(quantity => (
            quantity._isEditable
              ? <Box marginBottom={1} key={quantity.name} data-testid={"visible-quantity"}>
                <PropertyEditor
                  quantityDef={quantity}
                  value={section?.[quantity.name]} onChange={value => handleChange(quantity, value)}
                />
              </Box>
              : <Box key={quantity.name} data-testid={"visible-quantity"}>
                <QuantityTable className={classes.quantityTable} data={section}>
                  <QuantityRow>
                    <PropertyPreview quantityDef={quantity} section={section}/>
                  </QuantityRow>
                </QuantityTable>
              </Box>
          ))
        )
      }
    </div>
  )
})
SectionEditor.propTypes = {
  sectionDef: PropTypes.object.isRequired,
  section: PropTypes.object,
  onChange: PropTypes.func,
  showJson: PropTypes.bool,
  children: PropTypes.oneOfType([
    PropTypes.arrayOf(PropTypes.node),
    PropTypes.node
  ])
}

export default SectionEditor
