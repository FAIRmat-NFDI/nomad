// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import { renderNoAPI } from '../conftest.spec'
import { expectMethodologyItem } from '../entry/conftest.spec'
import { expectPlot, VisualizationState } from './conftest.spec'
import Trajectory, { trajectoryError, trajectoryPath } from './Trajectory'

test.each([
  ['no data', VisualizationState.NoData, false, false, false, undefined],
  ['loading', VisualizationState.Loading, undefined, false, false, 'trajectory-placeholder'],
  ['error', VisualizationState.Error, {invalid: 'data'}, false, false, undefined],
  ['valid', VisualizationState.Success, {time: [0, 1, 2], value: [0, 1, 2]}, false, false, undefined]
])('trajectory plot: %s', async (id, state, temperature, pressure, energyPotential, placeholderTestID) => {
  renderNoAPI(<Trajectory
    temperature={temperature}
    pressure={pressure}
    energyPotential={energyPotential}
  />)
  await expectPlot(state, placeholderTestID, trajectoryError)
})

test.each([
  ['no provenance', undefined],
  ['valid provenance', {molecular_dynamics: {time_step: 2e-15, ensemble_type: 'NVT'}}]
])('provenance is displayed correctly: %s', async (state, provenance) => {
  renderNoAPI(<Trajectory provenance={provenance}/>)
  expectMethodologyItem(
    'Molecular dynamics',
    provenance,
    `${trajectoryPath.join('.')}.provenance`
  )
})
