// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React, { useCallback, useMemo } from 'react'
import PropTypes from 'prop-types'
import { useSearchContext } from '../SearchContext'
import { Widget } from './Widget'
import { ActionCheckbox, ActionSelect } from '../../Actions'
import { Histogram } from '../input/InputHistogram'
import { getAxisConfig, scales } from '../../plotting/common'
import { useUnitContext } from '../../units/UnitContext'

/**
 * Displays a histogram widget.
 */
export const autorangeDescription = 'Automatically center the view on the data'
export const WidgetHistogram = React.memo((
{
  id,
  title,
  description,
  x,
  y,
  nbins,
  autorange,
  show_input,
  className
}) => {
  const { filterData, useSetWidget } = useSearchContext()
  const {units} = useUnitContext()
  const setWidget = useSetWidget(id)

  // Create final axis config for the plot
  const xAxis = useMemo(() => getAxisConfig(x, filterData, units), [x, filterData, units])

  const handleEdit = useCallback(() => {
    setWidget(old => { return {...old, editing: true } })
  }, [setWidget])

  const handleChangeScale = useCallback((value) => {
    setWidget(old => { return {...old, y: {...old.y, scale: value}} })
  }, [setWidget])

  return <Widget
    id={id}
    title={title || 'Histogram'}
    description={description}
    onEdit={handleEdit}
    className={className}
    actions={<>
      <ActionCheckbox
        tooltip={autorangeDescription}
        label="autorange"
        value={autorange}
        onChange={(value) => setWidget(old => ({...old, autorange: value}))}
      />
      <ActionSelect
        value={y.scale}
        options={scales}
        tooltip="Statistics scaling"
        onChange={handleChangeScale}
      />
    </>}
  >
    <Histogram
      x={xAxis}
      y={y}
      visible={true}
      nBins={nbins}
      anchored={true}
      autorange={autorange}
      showInput={show_input}
      showStatistics={true}
      aggId={id}
    />
  </Widget>
})

WidgetHistogram.propTypes = {
  id: PropTypes.string.isRequired,
  title: PropTypes.string,
  description: PropTypes.string,
  x: PropTypes.object,
  y: PropTypes.object,
  nbins: PropTypes.number,
  autorange: PropTypes.bool,
  show_input: PropTypes.bool,
  className: PropTypes.string
}
