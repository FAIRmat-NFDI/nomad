// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import { Box, Button, Dialog, DialogActions, DialogContent, DialogTitle, Typography } from '@material-ui/core'
import React, { useCallback, useState, useMemo } from 'react'
import PropTypes from 'prop-types'
import { useApi } from '../api'
import { useErrors } from '../errors'
import Markdown from '../Markdown'
import { useHistory } from 'react-router-dom'
import { ui, exampleUploads } from '../../config'

const ExampleUploadDialog = React.memo(function ExampleUploadDialog(props) {
  const { onSelect, ...dialogProps } = props

  const exampleUploadsConfig = useMemo(() => ui?.exampleUploads || {}, [])
  const filterExamples = useCallback(key => (
    (key => !exampleUploadsConfig.include || exampleUploadsConfig.include.includes(key)) &&
    (key => !exampleUploadsConfig.exclude || !exampleUploadsConfig.exclude.includes(key))
  ), [exampleUploadsConfig])

  const renderCategory = useCallback(category => {
    return Object.keys(category)
      .filter(filterExamples)
      .map(key => {
        const exampleUpload = category[key]
        return (
          <Box key={key} display="flex" flexDirection="row" marginBottom={2} alignItems="baseline">
            <Box marginRight={2} flexGrow={1}>
              <Typography variant="h6">{exampleUpload.title}</Typography>
              <Markdown>{`${exampleUpload.description}`}</Markdown>
            </Box>
            <Button
              variant="contained" color="primary" size="small"
              onClick={() => onSelect(exampleUpload)}
            >
              add
            </Button>
          </Box>
        )
      })
  }, [filterExamples, onSelect])

  return (
    <Dialog {...dialogProps} onClose={dialogProps.onClose}>
      <DialogTitle id="Uploads-dialogBox">Select a sample Upload</DialogTitle>
      <DialogContent>
        <Box maxHeight={800}>
          {Object.keys(exampleUploads).map(categoryKey => (
            <Box key={categoryKey} marginBottom={6}>
              <Typography variant='h5'>{categoryKey}</Typography>
              <Box marginTop={2}>{renderCategory(exampleUploads[categoryKey])}</Box>
            </Box>
          ))}
        </Box>
      </DialogContent>
      <DialogActions>
        <Button onClick={dialogProps.onClose}>cancel</Button>
      </DialogActions>
    </Dialog>
  )
})

ExampleUploadDialog.propTypes = {
  onClose: PropTypes.func.isRequired,
  onSelect: PropTypes.func.isRequired
}

export default function ExampleUploadButton(props) {
  const {api} = useApi()
  const {raiseError} = useErrors()
  const history = useHistory()

  const [isOpen, setOpen] = useState(false)

  const handleClickOpen = () => {
    setOpen(true)
  }

  const handleClose = () => setOpen(false)

  const handleSelect = (exampleUpload) => {
    api.post(`/uploads?example_upload_id=${exampleUpload.id}`)
      .then((data) => {
        history.push(`/user/uploads/upload/id/${data.upload_id}`)
      })
      .catch(raiseError)
      .finally(() => {
        setOpen(false)
      })
  }

  return (
    <div>
      <Button variant="contained" onClick={handleClickOpen}>
        Add Example Uploads
      </Button>
      <ExampleUploadDialog
        open={isOpen}
        onClose={handleClose}
        onSelect={handleSelect}
      />
    </div>
  )
}
ExampleUploadButton.propTypes = {
  isDisable: PropTypes.bool
}
