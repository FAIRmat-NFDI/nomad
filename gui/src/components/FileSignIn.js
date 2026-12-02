import React from 'react'
import PropTypes from 'prop-types'
import { Box, Button, Typography } from '@material-ui/core'
import { useKeycloak } from '@react-keycloak/web'

export default function FileSignIn({message}) {
  const { keycloak } = useKeycloak()
  return <Box p={2}>
    <Typography gutterBottom>{message}</Typography>
    <Button variant="contained" color="primary" onClick={() => keycloak.login()}>
      Sign in
    </Button>
  </Box>
}

FileSignIn.propTypes = {message: PropTypes.string.isRequired}
