// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import PropTypes from 'prop-types'
import {Button, Dialog, DialogActions, DialogContent, DialogTitle, makeStyles} from '@material-ui/core'
import DialogContentText from '@material-ui/core/DialogContentText'

const useStyles = makeStyles(theme => ({
  dialog: {
    width: '100%',
    minWidth: 400
  }
}))

const OverwriteExistingFileDialog = React.memo(({open, data, message, onOverwrite, onCancel}) => {
  const classes = useStyles()

  return <React.Fragment>
    <Dialog classes={{paper: classes.dialog}} open={open} disableEscapeKeyDown data-testid='overwrite-reference-dialog'>
      <DialogTitle>Overwrite file</DialogTitle>
      <DialogContent>
        <DialogContentText>
          {message || `There is already a file with the same name in this path. Do you want to overwrite the file?`}
        </DialogContentText>
      </DialogContent>
      <DialogActions>
        <span style={{flexGrow: 1}} />
        <Button onClick={onCancel} color="secondary">
          No
        </Button>
        <Button onClick={() => onOverwrite(data)} color="secondary">
          Yes
        </Button>
      </DialogActions>
    </Dialog>
  </React.Fragment>
})
OverwriteExistingFileDialog.propTypes = {
  open: PropTypes.bool,
  data: PropTypes.any,
  message: PropTypes.string,
  onOverwrite: PropTypes.func,
  onCancel: PropTypes.func
}

export default OverwriteExistingFileDialog
