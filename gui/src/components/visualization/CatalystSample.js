// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React, { } from 'react'
import PropTypes from 'prop-types'
import { QuantityTable, QuantityRow, QuantityCell } from '../Quantity'
import NoData from './NoData'
import Placeholder from './Placeholder'

/**
 * Shows a summary of catalyst properties.
 */
const CatalystSample = React.memo(({data}) => {
  const prefix = 'results.properties.catalytic.catalyst'
  const prefix2 = 'results.properties.catalytic.reaction'
  return data !== false
    ? data
      ? <QuantityTable>
        <QuantityRow>
          <QuantityCell value={data?.catalyst_name} quantity={`${prefix}.catalyst_name`}/>
          <QuantityCell value={data?.surface_area} quantity={`${prefix}.surface_area`}/>
          <QuantityCell value={data?.catalyst_type} quantity={`${prefix}.catalyst_type`}/>
          <QuantityCell value={data?.preparation_method} quantity={`${prefix}.preparation_method`}/>
        </QuantityRow>
        <QuantityRow>
          <QuantityCell value={data?.name} quantity={`${prefix2}.name`}/>
          <QuantityCell value={data?.temperature} quantity={`${prefix2}.reaction_conditions.temperature`}/>
          <QuantityCell value={data?.reactants.name} quantity={`${prefix2}.reactants.name`}/>
          <QuantityCell value={data?.reactants.conversion} quantity={`${prefix2}.reactants.conversion`}/>
          <QuantityCell value={data?.products.name} quantity={`${prefix2}.products.name`}/>
          <QuantityCell value={data?.products.selectivity} quantity={`${prefix2}.products.selectivity`}/>

        </QuantityRow>
      </QuantityTable>
      : <Placeholder />
    : <NoData />
})

CatalystSample.propTypes = {
  data: PropTypes.any
}

export default CatalystSample
