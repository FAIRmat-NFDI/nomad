// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import { renderSearchEntry, expectFilterTitle } from '../conftest.spec'
import WidgetHeader from './WidgetHeader'

test.each([
  [
    'label without unit',
    { quantity: 'results.material.n_elements' },
    {
      quantity: 'results.material.n_elements',
      label: 'N elements'
    }
  ],
  [
    'label with unit',
    { quantity: 'results.method.simulation.dft.hubbard_kanamori_model.u_effective'},
    {
      quantity: 'results.method.simulation.dft.hubbard_kanamori_model.u_effective',
      label: 'U effective',
      unit: 'eV'
    }
  ],
  [
    'full label',
    {quantity: 'results.properties.electronic.band_structure_electronic.band_gap.value'},
    {
      quantity: 'results.properties.electronic.band_structure_electronic.band_gap.value',
      label: 'Value',
      unit: 'eV'
    }
  ]
])('%s', async (name, input, output) => {
    renderSearchEntry(<WidgetHeader id="0" {...input}/>)
    await expectFilterTitle(
      undefined,
      output.label,
      output.description,
      output.unit,
      input.disableUnit
    )
  }
)
