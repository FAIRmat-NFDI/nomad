// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React, { } from 'react'
import PropTypes from 'prop-types'
import { SectionTable } from '../Quantity'
import { useUnitContext } from '../units/UnitContext'
import { withErrorHandler } from '../ErrorHandler'
import NoData from './NoData'
import Placeholder from './Placeholder'

export const bandGapError = "Could not load band gap."

// Band gap quantities to show. Saved as const object to prevent re-renders
const columns = {
  index: {label: 'Ch.', align: 'left'},
  value: {label: 'Value'},
  type: {label: 'Type', placeholder: '-'}
}

/**
 * Shows a summary of all band gap values, each displayed in a separate row of a
 * table.
 */
const BandGap = React.memo(({data, section, 'data-testid': testID}) => {
  const {units} = useUnitContext()
  const extendedColumns = {}
  if (data && data[0].label) {
    extendedColumns.label = {label: '', align: 'left'}
  }

  return data !== false
    ? data
      ? <SectionTable
        horizontal
        section={section || 'results.properties.electronic.band_structure_electronic.band_gap'}
        quantities={{...extendedColumns, ...columns}}
        data={{data: data}}
        units={units}
      />
      : <Placeholder data-testid={`${testID}-placeholder`} />
    : <NoData />
})

BandGap.propTypes = {
  data: PropTypes.oneOfType([
    PropTypes.arrayOf(PropTypes.shape({
      index: PropTypes.number,
      value: PropTypes.number,
      type: PropTypes.string,
      label: PropTypes.string
    })),
    PropTypes.oneOf([false, undefined]) // False for NoData, undefined for Placeholder,
  ]),
  section: PropTypes.string,
  'data-testid': PropTypes.string
}
BandGap.defaultProps = {
  'data-testid': 'band-gap'
}

export default withErrorHandler(bandGapError)(BandGap)
