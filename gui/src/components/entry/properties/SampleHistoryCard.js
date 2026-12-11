/* eslint-disable quotes */

// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React, { memo, useMemo } from 'react'
import PropTypes from 'prop-types'
import { PropertyCard } from './PropertyCard'
import { SearchContext, useSearchContext } from "../../search/SearchContext"
import { SearchResults } from "../../search/SearchResults"
import { cloneDeep } from "lodash"
import { defaultApp } from "../../../defaultApp"

const context = cloneDeep(defaultApp)
const columns = [
  {search_quantity: 'entry_name', title: 'Name', align: 'left', selected: true},
  {search_quantity: 'data.datetime#nomad.datamodel.metainfo.basesections.v1.Activity', title: 'Activity start time', align: 'left', selected: true},
  {search_quantity: 'entry_type', title: 'Entry type', align: 'left', selected: true},
  {search_quantity: 'entry_create_time', title: 'Entry creation time', align: 'left', selected: false},
  {search_quantity: 'upload_name', title: 'Upload name', align: 'left'},
  {search_quantity: 'upload_id', title: 'Upload id', align: 'left'},
  {search_quantity: 'upload_create_time', title: 'Upload time', align: 'left'},
  {search_quantity: 'authors', title: 'Authors', align: 'left', sortable: false},
  {search_quantity: 'results.eln.lab_ids', title: 'IDs'}
]

context.columns = columns
context.rows.details = { enabled: false }
context.rows.actions = { enabled: true }

const HistoryCard = memo(() => {
  const { useResults } = useSearchContext()
  const { data } = useResults()

  if (!data || data.length === 0) {
    return null
  }

  return (
    <PropertyCard title='History'>
      <SearchResults
        title='activity'
        multiSelect={false}
        PaperProps={{elevation: 0}}
      />
    </PropertyCard>
  )
})

const SampleHistoryUsingCard = memo(({ index }) => {
  const filtersLocked = useMemo(() => ({
    'entry_references.target_entry_id': [index.entry_id],
    'section_defs.definition_qualified_name': ['nomad.datamodel.metainfo.basesections.v1.Activity']
  }), [index.entry_id])

  if (!index.section_defs?.some(def => def?.definition_qualified_name === 'nomad.datamodel.metainfo.basesections.v1.Entity')) {
    return null
  }

  return (
    <SearchContext
      resource={context?.resource}
      initialPagination={context?.pagination}
      initialColumns={context?.columns}
      initialRows={context?.rows}
      initialMenu={context?.menu}
      initialFiltersLocked={filtersLocked}
      initialSearchSyntaxes={context?.search_syntaxes}
    >
      <HistoryCard />
    </SearchContext>
  )
})

SampleHistoryUsingCard.propTypes = {
  index: PropTypes.shape({
    entry_id: PropTypes.string.isRequired,
    section_defs: PropTypes.arrayOf(PropTypes.shape({
      definition_qualified_name: PropTypes.string.isRequired
    })).isRequired,
    entry_references: PropTypes.arrayOf(PropTypes.shape({
      target_entry_id: PropTypes.string.isRequired,
      target_path: PropTypes.string.isRequired
    }))
  }).isRequired
}

export default SampleHistoryUsingCard
