// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React, { useContext, useEffect, useState, useCallback } from 'react'
import PropTypes from 'prop-types'
import { DoesNotExist } from '../api'
import { useDataStore } from '../DataStore'
import { useHistory } from 'react-router-dom'
import { getUrl } from '../nav/Routes'
import { apiBase } from '../../config'

export const uploadPageContext = React.createContext()

export function useUploadPageContext() {
  return useContext(uploadPageContext)
}

const UploadPageContext = React.memo(function UploadPageContext({uploadId, children}) {
  const dataStore = useDataStore()
  dataStore.resetIfNeeded(uploadId)
  const [uploadStoreObj, setUploadStoreObj] = useState(dataStore.getUpload(apiBase, uploadId))

  const onUploadStoreUpdated = useCallback((oldStoreObj, newStoreObj) => {
    setUploadStoreObj(newStoreObj)
  }, [setUploadStoreObj])

  useEffect(() => {
    return dataStore.subscribeToUpload(apiBase, uploadId, onUploadStoreUpdated, true, true)
  }, [dataStore, uploadId, onUploadStoreUpdated])

  const history = useHistory()

  useEffect(() => {
    if (uploadStoreObj.error && uploadStoreObj.error instanceof DoesNotExist && uploadStoreObj.deletionRequested) {
      history.push(getUrl('user/uploads', new URL(window.location.href).pathname))
    }
  })

  return <uploadPageContext.Provider value={uploadStoreObj}>
    {children}
  </uploadPageContext.Provider>
})
UploadPageContext.propTypes = {
  uploadId: PropTypes.string.isRequired,
  children: PropTypes.oneOfType([
    PropTypes.arrayOf(PropTypes.node),
    PropTypes.node
  ])
}

export default UploadPageContext
