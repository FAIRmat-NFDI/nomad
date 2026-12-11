// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React, { useRef } from 'react'
import { renderNoAPI, screen } from '../conftest.spec'
import PlotScatter from './PlotScatter'
import { DType } from '../../utils'

const ScatterPlotWrapper = React.memo((props) => {
  const canvas = useRef()
  return <PlotScatter {...props} ref={canvas}/>
})

test.each([
  [
    'linear timestamp',
    {x: ["2014-12-01T00:00:00+00:00"], y: ["2015-12-01T00:00:00+00:00"]},
    {title: 'Test', dtype: DType.Timestamp, scale: 'linear'},
    ['Dec 1, 2014', 'Dec 1, 2015']
  ],
  [
    'undefined timestamp',
    {x: ["2014-12-01T00:00:00+00:00"], y: ["2015-12-01T00:00:00+00:00"]},
    {title: 'Test', dtype: DType.Timestamp, scale: undefined},
    ['Dec 1, 2014', 'Dec 1, 2015']
  ],
  [
    'log float',
    {x: [1, 10], y: [100, 1000]},
    {title: 'Test', dtype: DType.Float, scale: 'log'},
    ['1', '10', '100', '1000']
  ]
])('%s', async (id, data, axis, ticks) => {
  renderNoAPI(<ScatterPlotWrapper
    data={data}
    xAxis={axis}
    yAxis={axis}
  />)

  // Check that the correct plot ticks are found
  for (const tick of ticks) {
    expect(await screen.findByText(tick)).toBeInTheDocument()
  }
})
