// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import PropTypes from 'prop-types'
import { PropertyCard, PropertyGrid, PropertyItem } from './PropertyCard'
import { QuantityTable, QuantityRow, QuantityCell } from '../../Quantity'

/**
 * Displays a summary of material related properties for an entry.
 */
const MaterialCardFormula = React.memo(({index}) => {
  if (!index?.results?.material) {
    return null
  }

  return <PropertyCard title="Material">
    <PropertyGrid>
      <PropertyItem title="Composition" xs={12} height="auto">
        <QuantityTable data={index}>
          <QuantityRow>
            <QuantityCell quantity="results.material.chemical_formula_iupac"/>
            <QuantityCell quantity="results.material.chemical_formula_reduced"/>
          </QuantityRow>
          <QuantityRow>
            <QuantityCell quantity="results.material.chemical_formula_hill"/>
            <QuantityCell quantity="results.material.chemical_formula_descriptive"/>
          </QuantityRow>
          <QuantityRow>
            <QuantityCell quantity="results.material.elements"/>
            <QuantityCell quantity="results.material.n_elements"/>
          </QuantityRow>
        </QuantityTable>
      </PropertyItem>
    </PropertyGrid>
  </PropertyCard>
})

MaterialCardFormula.propTypes = {
  index: PropTypes.object
}

export default MaterialCardFormula
