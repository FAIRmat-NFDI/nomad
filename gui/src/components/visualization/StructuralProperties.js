// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import PropTypes from 'prop-types'
import { RadialDistributionFunctions } from './RadialDistributionFunction'
import { RadiiOfGyration } from './RadiusOfGyration'
import { PropertyGrid } from '../entry/properties/PropertyCard'

export const rdfPath = ['results', 'properties', 'structural', 'radial_distribution_function']
export const rdfError = 'Could not load radial distribution function data.'
export const rgPath = ['results', 'properties', 'structural', 'radius_of_gyration']

const StructuralProperties = React.memo(({
  index,
  properties,
  archive
}) => {
  // Find out which properties are present
  const hasRdf = properties.has('radial_distribution_function')
  const hasRg = properties.has('radius_of_gyration')

  return <PropertyGrid>
    {hasRdf && <RadialDistributionFunctions index={index} archive={archive}/>}
    {hasRg && <RadiiOfGyration index={index} archive={archive}/>}
  </PropertyGrid>
})

StructuralProperties.propTypes = {
  index: PropTypes.object.isRequired,
  properties: PropTypes.object.isRequired,
  archive: PropTypes.object
}

export default StructuralProperties
