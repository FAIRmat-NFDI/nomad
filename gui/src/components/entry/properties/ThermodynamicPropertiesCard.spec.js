// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import { screen, readArchive, renderNoAPI } from '../../conftest.spec'
import { expectTrajectory } from '../conftest.spec'
import ThermodynamicPropertiesCard from './ThermodynamicPropertiesCard'

let archive
let index
let properties

beforeAll(async () => {
  ({archive, index, properties} = await readArchive('../../../tests/states/archives/dft.json'))
})

test('correctly renders entry with a trajectory', async () => {
  renderNoAPI(<ThermodynamicPropertiesCard index={index} properties={properties} archive={archive}/>)
  expect(screen.queryByText('Thermodynamic properties')).toBeInTheDocument()
  expectTrajectory(index)
})
