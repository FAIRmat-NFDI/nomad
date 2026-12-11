// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import PropTypes from 'prop-types'
import { PropertyCard } from './PropertyCard'
import { resolveInternalRef } from '../../../utils'
import GeometryOptimization from '../../visualization/GeometryOptimization'

const GeometryOptimizationCard = React.memo(({index, archive, properties}) => {
  const geoOptProps = index?.results?.properties?.geometry_optimization

  // Find out which properties are present. If only one step is calculated
  // (n_calculations == 1 and none of the convergence criteria are available),
  // the card will not be displayed.
  const hasEnergies = properties.has('geometry_optimization') &&
    index?.results?.properties?.n_calculations > 1
  const hasConvergence = properties.has('geometry_optimization') &&
    (
      index?.results?.properties?.geometry_optimization?.final_energy_difference ||
      index?.results?.properties?.geometry_optimization?.final_displacement_maximum ||
      index?.results?.properties?.geometry_optimization?.final_force_maximum
    )

  // Do not show the card if none of the properties are available
  if (!hasEnergies && !hasConvergence) {
    return null
  }

  // Resolve energies
  let energies = hasEnergies ? null : false
  const energiesArchive = archive?.results?.properties?.geometry_optimization?.energies
  if (hasEnergies && energiesArchive) {
    energies = resolveInternalRef(energiesArchive, archive)
  }

  // Resolve convergence properties
  const convergence = hasConvergence ? geoOptProps : false

  return <PropertyCard title="Geometry optimization">
    <GeometryOptimization
      energies={energies}
      convergence={convergence}
    />
  </PropertyCard>
})

GeometryOptimizationCard.propTypes = {
  index: PropTypes.object.isRequired,
  properties: PropTypes.object.isRequired,
  archive: PropTypes.object
}

export default GeometryOptimizationCard
