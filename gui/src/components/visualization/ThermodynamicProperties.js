// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React, { } from 'react'
import PropTypes from 'prop-types'
import { PropertyGrid, PropertyItem } from '../entry/properties/PropertyCard'
import { Trajectories } from './Trajectory'

/**
 * Shows a summary of thermodynamic properties for the given entry data.
 */
const ThermodynamicProperties = React.memo(({index, archive}) => {
  return <PropertyGrid>
    <PropertyItem xs={12} title="Trajectory" height="auto">
      <Trajectories index={index} archive={archive}/>
    </PropertyItem>
  </PropertyGrid>
})

ThermodynamicProperties.propTypes = {
  index: PropTypes.any,
  archive: PropTypes.any
}

export default ThermodynamicProperties
