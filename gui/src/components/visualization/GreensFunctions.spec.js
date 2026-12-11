// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import { renderNoAPI } from '../conftest.spec'
import { expectPlot, VisualizationState } from './conftest.spec'
import GreensFunctions, { gfError } from './GreensFunctions'

const greens_function_freq_im = 'gfs-greens_function_freq_im-placeholder'

test.each([
  ['no data', VisualizationState.NoData, {greens_function_freq_im: false}, undefined],
  ['loading', VisualizationState.Loading, {greens_function_freq_im: undefined}, undefined],
  ['error: invalid data layout', VisualizationState.Error, {invalid: 'data'}, undefined],
  [
    'valid',
    VisualizationState.Success,
    {greens_function_freq_im: [{x: [0, 1], y: [[0, 1]]}]},
    {magnetic_state: 'paramagnetic'}
  ]
])('greens functions: %s', async (id, state, data, provenance) => {
  renderNoAPI(<GreensFunctions data={data} provenance={provenance} />)
  await expectPlot(state, greens_function_freq_im, gfError)
})
