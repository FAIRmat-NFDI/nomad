// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import PropTypes from 'prop-types'
import { PropertyCard } from './PropertyCard'
import OptoelectronicProperties from '../../visualization/OptoelectronicProperties'

const SolarCellPropertiesCard = React.memo(({index, properties, archive}) => {
  // Find out which properties are present
  const hasSc = properties.has('solar_cell')

  // Do not show the card if none of the properties are available
  if (!hasSc) {
    return null
  }

  // Resolve solar cell data
  const solarCell = index?.results?.properties?.optoelectronic?.solar_cell || false

  return <PropertyCard title="Solar Cell Properties">
    <OptoelectronicProperties solarCell={solarCell}/>
  </PropertyCard>
})

SolarCellPropertiesCard.propTypes = {
  index: PropTypes.object.isRequired,
  properties: PropTypes.object.isRequired,
  archive: PropTypes.object
}

export default SolarCellPropertiesCard
