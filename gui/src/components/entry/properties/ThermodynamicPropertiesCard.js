// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import PropTypes from 'prop-types'
import { PropertyCard } from './PropertyCard'
import ThermodynamicProperties from '../../visualization/ThermodynamicProperties'

/**
 * Card displaying molecular dynamics properties.
 */
const ThermodynamicPropertiesCard = React.memo(({index, properties, archive}) => {
  // Check what data is available and do not show the card if none of the
  // properties are available.
  const hasTrajectory = properties.has('trajectory')
  if (!hasTrajectory) return null

  return <PropertyCard title="Thermodynamic properties">
    <ThermodynamicProperties index={index} archive={archive} />
  </PropertyCard>
})

ThermodynamicPropertiesCard.propTypes = {
  index: PropTypes.object.isRequired,
  properties: PropTypes.object.isRequired,
  archive: PropTypes.object
}

export default ThermodynamicPropertiesCard
