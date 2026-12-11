// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React, { useCallback, useMemo } from 'react'
import clsx from 'clsx'
import PropTypes from 'prop-types'
import { cloneDeep, isNil } from 'lodash'
import { object, string, number } from 'yup'
import { makeStyles } from '@material-ui/core/styles'
import { Edit } from '@material-ui/icons'
import { Action } from '../../Actions'
import WidgetHeader from './WidgetHeader'

/**
 * A thin wrapper for displaying widgets.
 */
const useStyles = makeStyles(theme => ({
  root: {
    display: 'flex',
    flexDirection: 'column'
  }
}))
export const Widget = React.memo(({
  id,
  quantity,
  title,
  description,
  onEdit,
  className,
  children,
  actions
}) => {
  const styles = useStyles()

  const handleEdit = useCallback(() => {
    onEdit && onEdit()
  }, [onEdit])

  const actionsFinal = useMemo(() => {
    return <>
      {!!actions && actions}
      <Action tooltip='Edit' onClick={handleEdit}>
        <Edit fontSize="small"/>
      </Action>
    </>
  }, [handleEdit, actions])

  return <div className={clsx(styles.root, className)}>
    <WidgetHeader
      id={id}
      quantity={quantity}
      label={title}
      description={description}
      actions={actionsFinal}
      anchored
    />
    {children}
  </div>
})

Widget.propTypes = {
  id: PropTypes.string.isRequired,
  quantity: PropTypes.string,
  title: PropTypes.string,
  description: PropTypes.string,
  onEdit: PropTypes.func,
  className: PropTypes.string,
  children: PropTypes.node,
  actions: PropTypes.node
}

export const schemaLayout = object({
  x: number().test(
    'is-integer-or-infinity',
    // eslint-disable-next-line no-template-curly-in-string
    '${path} is not a valid integer number',
    (value, context) => Number.isInteger(value) || value === Infinity || isNil(value)
  ),
  y: number().integer(),
  w: number().integer(),
  h: number().integer(),
  minW: number().integer(),
  minH: number().integer()
})
export const schemaWidget = object({
  type: string().required(),
  title: string(),
  description: string().optional(),
  layout: object({
    sm: schemaLayout,
    md: schemaLayout,
    lg: schemaLayout,
    xl: schemaLayout,
    xxl: schemaLayout
  }),
  id: string().strip(),
  editing: string().strip(),
  visible: string().strip()
})
export const schemaAxisBase = object({
  scale: string().nullable()
})
export const schemaAxis = object({
  search_quantity: string().required(),
  unit: string().nullable(),
  title: string().nullable(),
  scale: string().nullable()
})
export const schemaAxisOptional = object({
  search_quantity: string().nullable(),
  unit: string().nullable(),
  title: string().nullable(),
  scale: string().nullable()
})
export const schemaMarkers = object({
  color: schemaAxisOptional
})

/**
 * Transforms a list of widgets into the internal object representation.
 * @param {array} widgetList Array of widget configs.
 */
export function getWidgetsObject(widgetList) {
  const widgets = cloneDeep(widgetList)
  return widgets
    ? Object.fromEntries(widgets.map((widget, index) => {
      return [
        index.toString(),
        {...widget, id: index.toString(), editing: false, visible: true}
      ]
    }))
    : {}
}
