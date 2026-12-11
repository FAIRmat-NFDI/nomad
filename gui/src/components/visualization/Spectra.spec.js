// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import { renderNoAPI } from '../conftest.spec'
import { expectPlot, VisualizationState } from './conftest.spec'
import Spectra, { spectraError } from './Spectra'

test.each([
  ['no data', VisualizationState.NoData, false, undefined],
  ['loading', VisualizationState.Loading, undefined, 'spectra-placeholder'],
  ['error: invalid data layout', VisualizationState.Error, {invalid: 'data'}, undefined],
  ['valid', VisualizationState.Success, [{energies: [0, 1, 2], intensities: [0, 2, 1], label: 'computation', type: 'XAS'}], undefined]
])('spectra: %s', async (id, state, data, spectraID) => {
  renderNoAPI(<Spectra data={data} />)
  await expectPlot(state, spectraID, spectraError)
})
