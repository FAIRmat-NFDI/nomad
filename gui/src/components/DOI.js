// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import PropTypes from 'prop-types'
import { withStyles, IconButton, Tooltip, Link } from '@material-ui/core'
import ClipboardIcon from '@material-ui/icons/Assignment'
import { CopyToClipboard } from 'react-copy-to-clipboard'

class DOIUnstyled extends React.Component {
  static propTypes = {
    classes: PropTypes.object.isRequired,
    doi: PropTypes.string.isRequired,
    parentheses: PropTypes.bool
  }

  static defaultProps = {
    parentheses: false
  }

  static styles = theme => ({
    root: {
      display: 'inline-flex',
      alignItems: 'center',
      flexDirection: 'row',
      flexWrap: 'nowrap'
    }
  })

  render() {
    const {classes, doi, parentheses} = this.props
    const url = `https://doi.org/${doi}`
    return <span className={classes.root}>
      {parentheses && <div style={{marginRight: 0}}>(</div>}
      <Link href={url}>{doi}</Link>
      <CopyToClipboard
        text={url} onCopy={() => null}
      >
        <Tooltip title={`Copy DOI to clipboard`}>
          <IconButton style={{margin: 3, marginRight: 0, padding: 4}}>
            <ClipboardIcon style={{fontSize: 16}} />
          </IconButton>
        </Tooltip>
      </CopyToClipboard>
      {parentheses && <div style={{marginRight: 0}}>)</div>}
    </span>
  }
}

export const DOI = withStyles(DOIUnstyled.styles)(DOIUnstyled)
