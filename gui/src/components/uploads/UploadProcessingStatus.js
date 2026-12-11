// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import { CircularProgress, Grid, makeStyles, Paper, Slide, Typography } from '@material-ui/core'
import Page from '../Page'
import { useUploadPageContext } from './UploadPageContext'

const useStyles = makeStyles(theme => ({
  root: {
    position: 'absolute',
    bottom: 0,
    left: 0,
    right: 0,
    padding: theme.spacing(2),
    zIndex: 1000
  }
}))

const UploadProcessingStatus = React.memo(function ProcessingStatus() {
  const {isProcessing, upload} = useUploadPageContext()
  const classes = useStyles()

  if (!upload) {
    return null
  }

  return (
    <Slide direction="up" in={isProcessing} mountOnEnter unmountOnExit>
      <Paper className={classes.root} elevation={3}>
        <Page limitedWidth>
          <Grid container spacing={2} alignItems="center">
            <Grid item>
              <CircularProgress />
            </Grid>
            <Grid item style={{flexGrow: 1}}>
              <Typography>Upload is processing ...</Typography>
              <Typography>{upload.last_status_message}</Typography>
            </Grid>
          </Grid>
        </Page>
      </Paper>
    </Slide>
  )
})

export default UploadProcessingStatus
