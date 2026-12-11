// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React, { } from 'react'
import PropTypes from 'prop-types'
import { SectionTable } from '../Quantity'
import { PropertyGrid, PropertyItem } from '../entry/properties/PropertyCard'
import EnergyVolumeCurve from '../visualization/EnergyVolumeCurve'

/**
 * Shows a summary of Mechanical properties.
 */
const modulusQuantities = {
  type: {label: 'Type', align: 'left'},
  value: {label: 'Value', align: 'right'}
}
const MechanicalProperties = React.memo(({
  evCurves,
  bulkModulus,
  shearModulus,
  units
}) => {
  return <PropertyGrid>
    {evCurves !== false && <PropertyItem title="Energy-volume curve" xs={12} height="500px">
      <EnergyVolumeCurve
        data={evCurves}
        units={units}
        data-testid="energy-volume-curve"
      />
    </PropertyItem>}
    <PropertyItem title="Bulk modulus" xs={6} height="auto">
      <SectionTable
        horizontal
        section="results.properties.mechanical.bulk_modulus"
        quantities={modulusQuantities}
        data={bulkModulus}
        units={units}
        data-testid="bulk-modulus"
      />
    </PropertyItem>
    <PropertyItem title="Shear modulus" xs={6} height="auto">
      <SectionTable
        horizontal
        section="results.properties.mechanical.shear_modulus"
        quantities={modulusQuantities}
        data={shearModulus}
        units={units}
        data-testid="shear-modulus"
      />
    </PropertyItem>
  </PropertyGrid>
})

MechanicalProperties.propTypes = {
  evCurves: PropTypes.any, // Set to false if not available, set to other falsy value to show placeholder.
  bulkModulus: PropTypes.any, // Set to false if not available, set to other falsy value to show placeholder.
  shearModulus: PropTypes.any, // Set to false if not available, set to other falsy value to show placeholder.
  units: PropTypes.object // Contains the unit configuration
}

export default MechanicalProperties
