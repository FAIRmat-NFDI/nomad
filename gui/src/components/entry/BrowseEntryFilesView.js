// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React, { useState, useEffect } from 'react'
import { Typography, makeStyles } from '@material-ui/core'
import { useErrors } from '../errors'
import FileBrowser from '../archive/FileBrowser'
import { useApi } from '../api'
import Page from '../Page'
import { useEntryStore } from './EntryContext'
import { createUploadUrl } from '../../utils'
import { apiBase } from '../../config'

const useStyles = makeStyles(theme => ({
  error: {
    marginTop: theme.spacing(2)
  }
}))
const BrowseEntryFilesView = React.memo((props) => {
  const {entryId} = useEntryStore()
  const classes = useStyles()
  const {api} = useApi()
  const {raiseError} = useErrors()

  const [data, setData] = useState(null)
  const [doesNotExist, setDoesNotExist] = useState(false)

  useEffect(() => {
    api.get(`/entries/${entryId}?include=mainfile&include=upload_id&include=writers&include=published`)
      .then(response => {
        setData(response.data)
      })
      .catch(error => {
        if (error.name === 'DoesNotExist') {
          setDoesNotExist(true)
        } else {
          raiseError(error)
        }
      })
  }, [setData, setDoesNotExist, api, raiseError, entryId])

  if (doesNotExist) {
    return (
      <Page>
        <Typography className={classes.error}>
          This entry does not exist.
        </Typography>
      </Page>
    )
  }
  if (data && data?.upload_id && data?.mainfile) {
    const lastSlash = data.mainfile.lastIndexOf('/')
    const mainfileDirname = lastSlash === -1 ? '' : data.mainfile.substr(0, lastSlash)
    const mainfileBasename = data.mainfile.split('/').pop()
    return <Page>
      <FileBrowser
        uploadUrl={createUploadUrl(apiBase, data.upload_id, mainfileDirname)} // TODO: deploymentUrl should come from entry context
        rootTitle="Entry files"
        highlightedItem={mainfileBasename}
      />
    </Page>
  } else {
    return <Page><Typography>loading ...</Typography></Page>
  }
})
BrowseEntryFilesView.propTypes = {}
export default BrowseEntryFilesView
