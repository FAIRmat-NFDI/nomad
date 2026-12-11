// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import { renderNoAPI } from '../conftest.spec'
import { expectVisualization, VisualizationState } from './conftest.spec'
import BandGap, { bandGapError } from './BandGap'

test.each([
  ['no data', VisualizationState.NoData, false],
  ['loading', VisualizationState.Loading, undefined],
  ['error: invalid data', VisualizationState.Error, "invalid data"]
])('band gap: %s', async (id, state, data) => {
  renderNoAPI(<BandGap data={data} />)
  await expectVisualization(state, 'band-gap-placeholder', bandGapError)
})
