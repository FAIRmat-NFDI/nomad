// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import { readArchive, renderNoAPI } from '../../conftest.spec'
import {
  expectComposition,
  expectLatticeParameters,
  expectStructure,
  expectSymmetry,
  expectNoStructure,
  expectNoSymmetry,
  expectNoLatticeParameters
} from '../conftest.spec'
import MaterialCard from './MaterialCard'
import { cloneDeep } from 'lodash'

let archive
let index
let properties

beforeAll(async () => {
  ({archive, index, properties} = await readArchive('../../../tests/states/archives/dft.json'))
})

test('correctly renders entry with all material information', async () => {
  renderNoAPI(<MaterialCard index={index} properties={properties} archive={archive}/>)
  expectComposition(index)
  expectSymmetry(index)
  expectLatticeParameters(index)
  await expectStructure(index)
})

test('correctly renders material without symmetry information', async () => {
  const indexNew = cloneDeep(index)
  delete indexNew.results.material.symmetry
  renderNoAPI(<MaterialCard index={indexNew} properties={properties} archive={archive}/>)
  expectComposition(indexNew)
  expectNoSymmetry(indexNew)
  expectLatticeParameters(indexNew)
  await expectStructure(indexNew)
})

test('correctly renders material without lattice information', async () => {
  const indexNew = cloneDeep(index)
  delete indexNew.results.properties.structures.structure_original.lattice_parameters
  delete indexNew.results.properties.structures.structure_conventional.lattice_parameters
  delete indexNew.results.properties.structures.structure_primitive.lattice_parameters
  renderNoAPI(<MaterialCard index={indexNew} properties={properties} archive={archive}/>)
  expectComposition(indexNew)
  expectSymmetry(indexNew)
  expectNoLatticeParameters(indexNew)
  await expectStructure(indexNew)
})

test('correctly renders material without any structure information', async () => {
  const indexNew = cloneDeep(index)
  delete indexNew.results.properties.structures
  renderNoAPI(<MaterialCard index={indexNew} properties={properties} archive={archive}/>)
  expectComposition(indexNew)
  expectSymmetry(indexNew)
  expectNoLatticeParameters(indexNew)
  expectNoStructure(indexNew)
})
