// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import PropTypes from 'prop-types'
import { PropertyCard, PropertyGrid, PropertyItem } from './PropertyCard'
import Spectra from '../../visualization/Spectra'

/**
 * Card displaying spectroscopic properties.
*/
const SpectroscopicPropertiesCard = React.memo(({index, properties, archive}) => {
  // Find out which properties are present
  const hasSpectra = properties.has('spectra')

  // Do not show the card if none of the properties are available
  if (!hasSpectra) return null

  // Check index for which types of spectras exist. Create a mapping based on
  // this: this will allow the GUI to show a placeholder while the data is
  // loaded from archive.
  const spectras = hasSpectra ? {} : false
  for (const spectra of index?.results?.properties?.spectroscopic?.spectra) {
    spectras[spectra.type] = undefined
  }

  // When archive is loaded, fill out the information
  if (archive) {
    let spectraReferences = archive?.results?.properties?.spectroscopic?.spectra || []
    if (!Array.isArray(spectraReferences)) spectraReferences = [spectraReferences]
    if (spectraReferences) {
      for (const spectra of spectraReferences) {
        const data = {}
        data.type = spectra.type
        data.label = spectra.label === 'computation' ? 'comp.' : 'exp.'
        data.intensities = spectra.intensities
        data.energies = spectra.energies
        if (data.energies) {
          if (spectras[spectra.type]) {
            spectras[spectra.type].push(data)
          } else {
            spectras[spectra.type] = [data]
          }
        }
      }
    }
  }

  return <PropertyCard title="Spectroscopic properties">
    <PropertyGrid>
    {spectras && Object.entries(spectras).map(([key, value]) => {
      return <PropertyItem key={key} title={key} xs={12}>
        <Spectra
          data={value}
          layout={{yaxis: {autorange: true}}}
        />
      </PropertyItem>
    })}
    </PropertyGrid>
  </PropertyCard>
})

SpectroscopicPropertiesCard.propTypes = {
  index: PropTypes.object.isRequired,
  properties: PropTypes.object.isRequired,
  archive: PropTypes.object
}

export default SpectroscopicPropertiesCard
