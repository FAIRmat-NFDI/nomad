// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import PropTypes from 'prop-types'
import FileBrowser from '../archive/FileBrowser'
import Page from '../Page'
import { useUploadPageContext } from './UploadPageContext'
import { createUploadUrl } from '../../utils'
import { Typography } from '@material-ui/core'

const UploadFilesView = React.memo(function UploadFilesView() {
  const {deploymentUrl, uploadId, error, hasUpload} = useUploadPageContext()

  if (!hasUpload) {
    return <Page limitedWidth>
      {(error ? <Typography>{error.apiMessage || error.message || 'Failed to load'}</Typography> : <Typography>loading ...</Typography>)}
    </Page>
  }

  return <Page>
    <FileBrowser
      uploadUrl={createUploadUrl(deploymentUrl, uploadId, '')}
      rootTitle="Upload files"
    />
  </Page>
})
UploadFilesView.propTypes = {
  uploadId: PropTypes.string
}
export default UploadFilesView
