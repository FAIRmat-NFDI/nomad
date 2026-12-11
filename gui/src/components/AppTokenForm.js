// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import { React, useEffect, useState } from 'react'

import { addSeconds, endOfDay, format, formatDistanceToNow, getUnixTime, isValid,
         subDays } from "date-fns"
import { Box, IconButton, Tooltip, makeStyles } from '@material-ui/core'
import ClipboardIcon from '@material-ui/icons/Assignment'
import { DatePicker } from '@material-ui/pickers'
import { CopyToClipboard } from 'react-copy-to-clipboard'
import { useKeycloak } from '@react-keycloak/web'
import { LoginRequired, useApi } from './api'
import { appTokenMaxExpiresIn } from '../config'
import { useErrors } from './errors'

const useStyles = makeStyles({
  root: {
    padding: 0
  }
})

export default function AppTokenForm() {
  const classes = useStyles()
  const {keycloak} = useKeycloak()
  const {api} = useApi()
  const errors = useErrors()

  const [error, setError] = useState()
  const [dateValue, setDateValue] = useState(new Date())
  const [token, setToken] = useState()

  let maxDate = subDays(addSeconds(new Date(), appTokenMaxExpiresIn), 1)
  if (!isValid(maxDate)) maxDate = undefined

  useEffect(() => {
    if (error) setError(undefined)

    const expiresAt = endOfDay(dateValue)
    const expiresInS = getUnixTime(expiresAt) - getUnixTime(new Date())
    api.get(`/auth/app_token?expires_in=${expiresInS}`)
      .then((response) => {
        setToken(response.app_token)
      })
      .catch((exception) => {
        setToken(undefined)

        if (exception.status !== 422) {
          if (exception.status !== 401) {
            errors.raiseError(exception)
          }
          return
        }

        const limitExpiresInS = exception.apiMessage[0].ctx.limit_value
        const limitExpiresAt = subDays(addSeconds(new Date(), limitExpiresInS), 1)
        setError(`Choose not later than ${format(limitExpiresAt, 'yyyy-MM-dd')} ` +
                 `(in ${formatDistanceToNow(limitExpiresAt)}).`)
      })
  }, [dateValue, api, setToken, error, errors])

  const handleDateChange = value => setDateValue(value)

  return (
    <LoginRequired classes={{root: classes.root}}>
      <Box display="flex" marginTop={1}>
        <DatePicker
          autoOk
          error={error}
          helperText={error}
          disabled={!keycloak.authenticated}
          disablePast
          maxDate={maxDate}
          size='small'
          variant='inline'
          inputVariant='filled'
          label='App token expires after'
          onChange={handleDateChange}
          format='yyyy-MM-dd'
          value={dateValue}
        />
        <Box marginLeft={1}>
          <CopyToClipboard text={token} >
            <Tooltip title="Copy token to clipboard">
              <IconButton disabled={!token}>
                <ClipboardIcon />
              </IconButton>
            </Tooltip>
          </CopyToClipboard>
        </Box>
      </Box>
    </LoginRequired>
  )
}
