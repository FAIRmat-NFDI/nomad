// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import PropTypes from 'prop-types'
import { PropertyCard } from './PropertyCard'
import { useUnitContext } from '../../units/UnitContext'
import { getLocation, resolveInternalRef } from '../../../utils'
import { refPath } from '../../archive/metainfo'
import VibrationalProperties from '../../visualization/VibrationalProperties'

/**
 * Card displaying vibrational properties.
 */
const VibrationalPropertiesCard = React.memo(({index, properties, archive}) => {
  const {units} = useUnitContext()
  const urlPrefix = `${getLocation()}/data`

  // Find out which properties are present
  const hasDos = properties.has('dos_phonon')
  const hasBs = properties.has('band_structure_phonon')
  const hasEnergyFree = properties.has('energy_free_helmholtz')
  const hasHeatCapacity = properties.has('heat_capacity_constant_volume')

  // Do not show the card if none of the properties are available
  if (!hasDos && !hasBs && !hasEnergyFree && !hasHeatCapacity) {
    return null
  }

  // Resolve phonon DOS
  let dos = hasDos ? null : false
  const dosData = archive?.results?.properties?.vibrational?.dos_phonon
  if (dosData) {
    dos = {}
    dos.energies = resolveInternalRef(dosData.energies, archive)
    dos.densities = resolveInternalRef(dosData.total, archive).map(dos => dos.value)
    dos.m_path = `${urlPrefix}/${refPath(dosData.energies.split('/').slice(0, -1).join('/'))}`
    dos = [dos]
  }

  // Resolve phonon band structure
  let bs = hasBs ? null : false
  const bsData = archive?.results?.properties?.vibrational?.band_structure_phonon
  if (bsData) {
    bs = {}
    bs.segment = resolveInternalRef(bsData.segment, archive)
    bs.m_path = `${urlPrefix}/${refPath(bsData.segment[0].split('/').slice(0, -2).join('/'))}`
    bs = [bs]
  }

  // Resolve free energy
  let energyFree = hasEnergyFree ? null : false
  const energyFreeData = archive?.results?.properties?.vibrational?.energy_free_helmholtz
  if (energyFreeData) {
    energyFree = {}
    energyFree.energies = resolveInternalRef(energyFreeData.energies, archive)
    energyFree.temperatures = resolveInternalRef(energyFreeData.temperatures, archive)
    energyFree.m_path = `${urlPrefix}/${refPath(energyFreeData.energies)}`
  }

  // Resolve heat capacity
  let heatCapacity = hasHeatCapacity ? null : false
  const heatCapacityData = archive?.results?.properties?.vibrational?.heat_capacity_constant_volume
  if (heatCapacityData) {
    heatCapacity = {}
    heatCapacity.heat_capacities = resolveInternalRef(heatCapacityData.heat_capacities, archive)
    heatCapacity.temperatures = resolveInternalRef(heatCapacityData.temperatures, archive)
    heatCapacity.m_path = `${urlPrefix}/${refPath(heatCapacityData.heat_capacities)}`
  }

  // TODO implement plotting of multiple dos and bs data
  return <PropertyCard title="Vibrational properties">
    <VibrationalProperties
      bs={bs}
      dos={dos}
      heatCapacity={heatCapacity}
      freeEnergy={energyFree}
      units={units}
    />
  </PropertyCard>
})

VibrationalPropertiesCard.propTypes = {
  index: PropTypes.object.isRequired,
  properties: PropTypes.object.isRequired,
  archive: PropTypes.object
}

export default VibrationalPropertiesCard
