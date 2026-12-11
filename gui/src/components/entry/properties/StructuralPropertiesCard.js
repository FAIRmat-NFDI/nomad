// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import PropTypes from 'prop-types'
import { PropertyCard } from './PropertyCard'
import StructuralProperties from '../../visualization/StructuralProperties'

/**
 * Card for displaying structural properties.
 */
const StructuralPropertiesCard = React.memo(({index, properties, archive}) => {
  // Check what data is available and do not show the card if none of the properties are
  // available.
   // Find out which properties are present
  const hasRdf = properties.has('radial_distribution_function')
  const hasRg = properties.has('radius_of_gyration')

  // Do not show the card if none of the properties are available
  if (!hasRdf && !hasRg) {
    return null
  }

  return <PropertyCard title="Structural properties">
    <StructuralProperties
      index={index}
      properties={properties}
      archive={archive}
    />
  </PropertyCard>
})

StructuralPropertiesCard.propTypes = {
  index: PropTypes.object.isRequired,
  properties: PropTypes.object.isRequired,
  archive: PropTypes.object
}

export default StructuralPropertiesCard
