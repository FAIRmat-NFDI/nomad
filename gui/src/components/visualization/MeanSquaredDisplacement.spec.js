// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import { renderNoAPI } from '../conftest.spec'
import { expectPlot, VisualizationState } from './conftest.spec'
import MeanSquaredDisplacement, { msdError } from './MeanSquaredDisplacement'

test.each([
  ['no data', VisualizationState.NoData, {molecular: false}, undefined],
  ['loading', VisualizationState.Loading, {molecular: undefined}, 'mean-squared-displacement-molecular-placeholder'],
  ['error: data cannot be false', VisualizationState.Error, false, undefined],
  ['error: data cannot be undefined', VisualizationState.Error, undefined, undefined],
  ['error: invalid data layout', VisualizationState.Error, {invalid: "data"}, undefined],
  ['valid', VisualizationState.Success, {molecular: [{label: 'MOL', times: [0, 1], value: [0, 1], diffusion_constant_value: 2.1, diffusion_constant_errors: 0.98}]}, undefined]
])('msd plot: %s', async (id, state, data, placeholderTestID) => {
  renderNoAPI(<MeanSquaredDisplacement msd={data} />)
  await expectPlot(state, placeholderTestID, msdError)
})
