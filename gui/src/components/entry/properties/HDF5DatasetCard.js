/* eslint-disable quotes */

// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import PropTypes from 'prop-types'
import { resolveNomadUrlNoThrow } from '../../../utils'
import { useEntryStore } from '../EntryContext'
import { useMetainfoDef } from '../../archive/metainfo'
import { PropertyCard } from './PropertyCard'
import H5WebSectionView from '../../archive/H5WebSectionView'

const HDF5DatasetCard = React.memo(function HDF5DatasetCard({archive}) {
  const {url, uploadId} = useEntryStore()
  const root = archive?.data || archive?.workflow2
  // const m_def = root?.m_def_id ? `${root.m_def}@${root.m_def_id}` : root?.m_def
  const m_def = root?.m_def
  const mDefUrl = url && resolveNomadUrlNoThrow(m_def, url)
  const mDef = useMetainfoDef(mDefUrl)

  if (!mDef?.m_annotations?.h5web) {
    return null
  }

  return (
    <PropertyCard title='HDF5 Data'>
      <H5WebSectionView section={root} def={mDef} uploadId={uploadId}></H5WebSectionView>
    </PropertyCard>
  )
})
HDF5DatasetCard.propTypes = {
  archive: PropTypes.object.isRequired
}

export default HDF5DatasetCard
