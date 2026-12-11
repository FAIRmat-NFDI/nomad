// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React, { } from 'react'
import PropTypes from 'prop-types'
import { QuantityTable, QuantityRow, QuantityCell } from '../Quantity'
import NoData from './NoData'
import Placeholder from './Placeholder'

/**
 * Shows a summary of solar cell properties.
 */
const SolarCell = React.memo(({data}) => {
  const prefix = 'results.properties.optoelectronic.solar_cell'
  return data !== false
    ? data
      ? <QuantityTable>
        <QuantityRow>
          <QuantityCell value={data?.efficiency} quantity={`${prefix}.efficiency`}/>
          <QuantityCell value={data?.fill_factor} quantity={`${prefix}.fill_factor`}/>
          <QuantityCell value={data?.open_circuit_voltage} quantity={`${prefix}.open_circuit_voltage`}/>
          <QuantityCell value={data?.short_circuit_current_density} quantity={`${prefix}.short_circuit_current_density`}/>
        </QuantityRow>
        <QuantityRow>
          <QuantityCell value={data?.illumination_intensity} quantity={`${prefix}.illumination_intensity`}/>
          <QuantityCell value={data?.device_area} quantity={`${prefix}.device_area`}/>
          <QuantityCell value={data?.device_architecture} colSpan={2} quantity={`${prefix}.device_architecture`}/>
        </QuantityRow>
        <QuantityRow>
          <QuantityCell value={data?.absorber} colSpan={2} quantity={`${prefix}.absorber`}/>
          <QuantityCell value={data?.absorber_fabrication} colSpan={2} quantity={`${prefix}.absorber_fabrication`}/>
        </QuantityRow>
        <QuantityRow>
          <QuantityCell value={data?.device_stack} colSpan={4} maxWidth="none" quantity={`${prefix}.device_stack`}/>
        </QuantityRow>
      </QuantityTable>
      : <Placeholder />
    : <NoData />
})

SolarCell.propTypes = {
  data: PropTypes.any
}

export default SolarCell
