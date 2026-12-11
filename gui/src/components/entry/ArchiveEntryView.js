// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import { Card, CardContent, Typography, makeStyles } from '@material-ui/core'
import ArchiveBrowser from '../archive/ArchiveBrowser'
import Page from '../Page'
import { useEntryStore } from './EntryContext'
import { ApiDataContext } from '../buttons/SourceDialogButton'

export const help = `
The NOMAD **archive** provides data and meta-data in a common hierarchical format based on
well-defined quantity definitions that we call *metainfo*. This representation
is independent from the raw data format and provides a homogenous data stock.

You can click the various quantity values to see the quantity definition. Similarly,
you can click section names to get more information. Browse the *metainfo* to
learn more about NOMAD's archive format [here](/metainfo).
`

const useStyles = makeStyles(theme => ({
  archiveBrowser: {
    marginTop: theme.spacing(2)
  },
  error: {
    marginTop: theme.spacing(2)
  },
  downloadFab: {
    zIndex: 1,
    right: 32,
    bottom: 32,
    position: 'fixed !important'
  }
}))

export default function ArchiveEntryView(props) {
  const classes = useStyles()
  const {url, archive, archiveApiData, exists} = useEntryStore('*')

  if (!exists) {
    return (
      <Page>
        <Typography className={classes.error}>
          No archive exists for this entry. Either the archive was not generated due
          to parsing or other processing errors (check the log tab), or the entry it
          self does not exist.
        </Typography>
      </Page>
    )
  }

  return (
    <Page width={'100%'}>
      {
        archive && typeof archive !== 'string'
          ? <div className={classes.archiveBrowser}>
            <ApiDataContext.Provider value={archiveApiData}>
              <ArchiveBrowser url={url} />
            </ApiDataContext.Provider>
          </div> : <div>{
            archive
              ? <div>
                <Typography>Processed data is not valid JSON. Displaying plain text instead.</Typography>
                <Card>
                  <CardContent>
                    <pre>{archive || ''}</pre>
                  </CardContent>
                </Card>
              </div>
              : <Typography>loading ...</Typography>
          }</div>
      }
    </Page>
  )
}
ArchiveEntryView.propTypes = {}
