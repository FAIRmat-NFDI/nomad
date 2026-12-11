// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React, { useState } from 'react'
import PropTypes from 'prop-types'
import Alert from '@material-ui/lab/Alert'
import { hasWebGLSupport } from '../utils'

export class ErrorHandler extends React.Component {
  state = {
    hasError: false
  }

  static getDerivedStateFromError(error) {
    return {
      hasError: true,
      error: error
    }
  }

  componentDidCatch(error, errorInfo) {
    console.log(error, errorInfo)
  }

  render() {
    if (this.state.hasError) {
      const msg = typeof this.props.message === 'string' ? this.props.message : this.props.message(this.state.error)
      return <Alert
        severity="error"
        className={this.props.className}
        classes={this.props.classes}
      >
        {msg}
      </Alert>
    }
    return this.props.children
  }
}
ErrorHandler.propTypes = ({
  children: PropTypes.node,
  message: PropTypes.oneOfType([PropTypes.string, PropTypes.func]), // Provide either a fixed error message or a callback that will receive the error details.
  classes: PropTypes.object,
  className: PropTypes.string
})

export const withErrorHandler = (message) => (WrappedComponent) => props => {
  return <ErrorHandler message={message}>
    <WrappedComponent {...props}></WrappedComponent>
  </ErrorHandler>
}
withErrorHandler.propTypes = ({
  message: PropTypes.oneOfType([PropTypes.string, PropTypes.func]) // Provide either a fixed error message or a callback that will receive the error details.
})

export const webGlError = 'Could not display the visualization as your browser does not support WebGL content.'
export const withWebGLErrorHandler = WrappedComponent => props => {
  const hasWebGL = useState(hasWebGLSupport())[0]

  // If WebGL is not available, the content cannot be shown.
  if (hasWebGL) {
    return WrappedComponent({...props})
  } else {
    return <Alert
      severity="info"
    >
      {webGlError}
    </Alert>
  }
}

withErrorHandler.propTypes = ({
  message: PropTypes.oneOfType([PropTypes.string, PropTypes.func]) // Provide either a fixed error message or a callback that will receive the error details.
})
