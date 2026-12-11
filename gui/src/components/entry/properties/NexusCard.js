/* eslint-disable quotes */

// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import PropTypes from 'prop-types'
import H5Web from '../../visualization/H5Web'
import { Card, makeStyles } from '@material-ui/core'

const useNexusCardStyles = makeStyles(theme => ({
  root: {
    height: 500
  }
}))

const VALID_NEXUS_PARSERS = [
  'pynxtools.nomad.entrypoints:nexus_parser',
  'pynxtools.nomad.parsers:nexus_parser',
  'pynxtools.nomad.parsers:nexus_parser_v2'
]

const NexusCard = React.memo(function NexusCard({index}) {
  const classes = useNexusCardStyles()
  if (!VALID_NEXUS_PARSERS.includes(index.parser_name)) {
    return null
  }
  return (
    <Card className={classes.root}>
      <H5Web upload_id={index.upload_id} filename={index.mainfile} initialPath="/"/>
    </Card>
  )
})
NexusCard.propTypes = {
  index: PropTypes.object.isRequired
}

export default NexusCard
