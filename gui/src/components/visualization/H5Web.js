import React, { useEffect, useState } from 'react'
import PropTypes from 'prop-types'
import { appBase, hasUnauthenticatedScope } from '../../config'
import { H5GroveProvider, App } from '@h5web/app'
import { useApi } from '../api'
import { useErrors } from '../errors'
import FileSignIn from '../FileSignIn'
import { canReadRawFiles, isFileAccessDenied } from '../rawFileAccess'
import axios from 'axios'

import '@h5web/lib/dist/styles.css'
import '@h5web/app/dist/styles.css'
import './H5Web.css'

const H5Web = ({source, ...props}) => {
  const {api} = useApi()
  const isAuthenticated = api?.keycloak?.authenticated
  const fileSource = source || 'raw'
  const isYamlPointer = Boolean(
    props.filename && (props.filename.includes('.yaml') || props.filename.includes('.yml'))
  )
  const canUseH5Grove = Boolean(isAuthenticated) || (
    hasUnauthenticatedScope('projects:read') &&
    hasUnauthenticatedScope('external_h5grove:read')
  )
  if (!canUseH5Grove || (isYamlPointer && !canReadRawFiles(isAuthenticated))) {
    return <FileSignIn message="Sign in to view this file." />
  }
  return <H5WebContent
    key={JSON.stringify([props.upload_id, props.filename, fileSource, isAuthenticated])}
    {...props}
    source={fileSource}
    isAuthenticated={isAuthenticated}
  />
}

const H5WebContent = ({upload_id, filename, initialPath = '/', sidebarOpen, source, isAuthenticated}) => {
  const {api} = useApi()
  const {raiseError} = useErrors()
  const [filepath, setFilepath] = useState(false)
  const [accessDenied, setAccessDenied] = useState(false)

  useEffect(() => {
    if (filename && upload_id) {
      if (filename.includes('.yaml') || filename.includes('.yml')) {
        api.get(`/uploads/${upload_id}/raw/${filename}`)
          .then(data => {
            const fname = data.match(/output:[ \t]*(.*nxs)/i)?.[1]
            setFilepath(fname)
          })
          .catch(error => {
            if (!isAuthenticated && isFileAccessDenied(error)) {
              setAccessDenied(true)
            } else {
              raiseError(error)
            }
          })
      } else {
        setFilepath(filename)
      }
    }
  }, [filepath, api, filename, upload_id, raiseError, isAuthenticated])

  if (accessDenied) {
    return <FileSignIn message="Sign in to view this file." />
  }
  if (filepath) {
    return (
      <H5GroveProvider
        url={appBase + '/h5grove/'}
        filepath={filepath}
        getExportURL={(format, dataset, selection) => async () => {
          const response = await axios.get(appBase + '/h5grove/data', {
            params: {
              file: filepath, upload_id: upload_id, format, path: dataset.path, source: source
            },
            headers: (api?.keycloak?.token ? {Authorization: "Bearer " + api?.keycloak?.token} : {})
          })
          return new File([response.data], "test." + format)
        }}
        axiosConfig={{
          params: {file: filepath, upload_id: upload_id, source: source},
          headers: (api?.keycloak?.token ? {Authorization: "Bearer " + api?.keycloak?.token} : {}),
          validateStatus: status => {
            if (!isAuthenticated && isFileAccessDenied({status})) {
              setAccessDenied(true)
            }
            return status >= 200 && status < 300
          }
        }}
      >
        <App disableDarkMode initialPath={initialPath} sidebarOpen={sidebarOpen}/>

      </H5GroveProvider>
    )
  }
  return 'Loading...'
}
H5Web.propTypes = {
  upload_id: PropTypes.string.isRequired,
  filename: PropTypes.string.isRequired,
  initialPath: PropTypes.string,
  sidebarOpen: PropTypes.bool,
  source: PropTypes.string
}
H5WebContent.propTypes = { ...H5Web.propTypes, isAuthenticated: PropTypes.bool }

export default H5Web
