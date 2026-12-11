// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import { renderNoAPI } from '../conftest.spec'
import { expectPlot, VisualizationState } from './conftest.spec'
import GeometryOptimization from './GeometryOptimization'

const errorMsg = 'Could not load geometry optimization data.'
test.each([
  [VisualizationState.NoData, false, undefined],
  [VisualizationState.Loading, undefined, 'geometry-optimization-plot-placeholder'],
  [VisualizationState.Error, {invalid: 'data'}, undefined],
  [VisualizationState.Success, [0, 1, 2, 3, 4], undefined]
])('%s', async (state, energies, placeholderTestID) => {
  const {container} = renderNoAPI(<GeometryOptimization energies={energies}/>)
  await expectPlot(state, placeholderTestID, errorMsg, container)
})
