// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React, { useEffect, useState } from 'react'
import { Typography, makeStyles } from '@material-ui/core'
import { matchPath, useLocation, useRouteMatch, useHistory } from 'react-router'
import {useApi} from './api'
import {useErrors} from './errors'
import { getUrl } from './nav/Routes'

const useStyles = makeStyles(theme => ({
  root: {
    padding: theme.spacing(3)
  }
}))

export default function ResolveDOI() {
  const classes = useStyles()
  const {api} = useApi()
  const {raiseError} = useErrors()
  const history = useHistory()
  const location = useLocation()
  const match = useRouteMatch()

  const [doesNotExist, setDoesNotExist] = useState(false)

  useEffect(() => {
    const entityType = match.path.split("/")[1]
    const endpoint = `/${entityType}s`
    const idField = `${entityType}_id`

    const doiMatch = matchPath(location.pathname, {
      path: `${match.path}/:doi*`
    })
    const { doi } = doiMatch.params

    api.get(endpoint, {doi: doi})
      .then(response => {
        if (response.pagination.total >= 1) {
          const id = response.data[0][idField]
          history.push(getUrl(`${entityType}/id/${id}`, location))
        } else {
          setDoesNotExist(true)
        }
      })
      .catch(raiseError)
  }, [setDoesNotExist, history, location, match, api, raiseError])

  let message = 'loading ...'

  if (doesNotExist) {
    message = 'This URL points to a dataset that does not exist.'
  }

  return (
    <Typography className={classes.root}>{message}</Typography>
  )
}
