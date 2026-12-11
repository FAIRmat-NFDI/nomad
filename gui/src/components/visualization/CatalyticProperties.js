// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import PropTypes from 'prop-types'
import { PropertyGrid, PropertyItem } from '../entry/properties/PropertyCard'
import CatalystSample from './CatalystSample'

// Displays the set of catalytic properties.
const CatalyticProperties = React.memo(({
  catalystSample
}) => {
  return <PropertyGrid>
    <PropertyItem title="Catalyst" xs={12} height="auto" minHeight="100px">
      <CatalystSample data={CatalystSample} />
    </PropertyItem>
  </PropertyGrid>
})

CatalyticProperties.propTypes = {
  catalystSample: PropTypes.any // Set to false if not available, set to other falsy value to show placeholder.
}

export default CatalyticProperties
