// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import { renderNoAPI } from '../conftest.spec'
import { expectPlot, VisualizationState } from './conftest.spec'
import RadiusOfGyration, { rgError } from './RadiusOfGyration'

test.each([
  ['no data', VisualizationState.NoData, {molecular: false}, undefined],
  ['loading', VisualizationState.Loading, {molecular: undefined}, 'radius-of-gyration-molecular-0-placeholder'],
  ['error: data cannot be false', VisualizationState.Error, false, undefined],
  ['error: data cannot be undefined', VisualizationState.Error, undefined, undefined],
  ['error: invalid data layout', VisualizationState.Error, {invalid: "data"}, undefined],
  ['valid', VisualizationState.Success, {molecular: [{label: 'MOL', time: [0, 1], value: [0, 1]}]}, undefined]
])('rg plot: %s', async (id, state, data, placeholderTestID) => {
  renderNoAPI(<RadiusOfGyration rg={data} />)
  await expectPlot(state, placeholderTestID, rgError)
})
