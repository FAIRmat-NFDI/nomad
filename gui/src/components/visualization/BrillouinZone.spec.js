// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import { renderNoAPI } from '../conftest.spec'
import { expectVisualization, VisualizationState } from './conftest.spec'
import BrillouinZone from './BrillouinZone'

test.each([
  ['no webgl', VisualizationState.NoWebGL, false]
])('brillouin zone: %s', async (id, state, data) => {
  renderNoAPI(<BrillouinZone data={data} />)
  await expectVisualization(state)
})
