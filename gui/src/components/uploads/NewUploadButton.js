// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import { Button } from '@material-ui/core'
import React, { useState } from 'react'
import { useHistory, useLocation } from 'react-router-dom'
import { useApi } from '../api'
import { useErrors } from '../errors'
import { getUrl } from '../nav/Routes'
import PropTypes from 'prop-types'

export default function NewUploadButton({...props}) {
  const {api} = useApi()
  const errors = useErrors()
  const history = useHistory()
  const location = useLocation()
  const [clicked, setClicked] = useState(false)
  const handleClick = () => {
    setClicked(true)
    api.post('/uploads')
      .then((upload) => {
        history.push(getUrl(`upload/id/${upload.upload_id}`, location))
      })
      .catch((error) => {
        setClicked(false)
        errors.raiseError(error)
      })
  }

  return <Button variant="contained" onClick={handleClick} disabled={clicked} {...props}>
    Create a new upload
  </Button>
}
NewUploadButton.propTypes = {
  isDisable: PropTypes.bool
}
