// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import PropTypes from 'prop-types'
import { PropertyGrid, PropertyItem } from '../entry/properties/PropertyCard'
import SolarCell from './SolarCell'

// Displays the set of optoelectronic properties.
const OptoelectronicProperties = React.memo(({
  bandGap,
  solarCell
}) => {
  return <PropertyGrid>
    <PropertyItem title="Solar cell" xs={12} height="auto" minHeight="100px">
      <SolarCell data={solarCell} />
    </PropertyItem>
  </PropertyGrid>
})

OptoelectronicProperties.propTypes = {
  bandGap: PropTypes.any, // Set to false if not available, set to other falsy value to show placeholder.
  solarCell: PropTypes.any // Set to false if not available, set to other falsy value to show placeholder.
}

export default OptoelectronicProperties
