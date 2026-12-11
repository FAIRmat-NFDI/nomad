// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import PropTypes from 'prop-types'
import { PropertyCard } from './PropertyCard'
import { MeanSquaredDisplacements } from '../../visualization/MeanSquaredDisplacement'

/**
 * Card for displaying dynamical properties.
 */
const DynamicalPropertiesCard = React.memo(({index, properties, archive}) => {
  // Check what data is available and do not show the card if none of the properties are
  // available.
  const hasMsd = properties.has('mean_squared_displacement')
  if (!hasMsd) return null

  return <PropertyCard title="Dynamical properties">
    {hasMsd && <MeanSquaredDisplacements index={index} archive={archive}/>}
  </PropertyCard>
})

DynamicalPropertiesCard.propTypes = {
  index: PropTypes.object.isRequired,
  properties: PropTypes.object.isRequired,
  archive: PropTypes.object
}

export default DynamicalPropertiesCard
