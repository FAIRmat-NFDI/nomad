// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import PropTypes from 'prop-types'
import { IconButton, makeStyles, Tooltip } from '@material-ui/core'
import CopyToClipboard from 'react-copy-to-clipboard'
import ClipboardIcon from '@material-ui/icons/Assignment'

const useStyles = makeStyles(theme => ({
  root: {
    display: 'flex',
    flexDirection: 'row',
    alignItems: 'center',
    '& div': {
      marginRight: theme.spacing(1)
    }
  }
}))

export default function WithButton({children, button, icon, tooltip, onClick, clipboard, ...rest}) {
  const classes = useStyles()

  if (!icon && clipboard) {
    icon = <ClipboardIcon style={{fontSize: 16}} />
    rest.size = rest.size || 'small'
  }

  if (!button) {
    button = <IconButton onClick={onClick} {...rest}>
      {icon}
    </IconButton>
  }

  if (tooltip) {
    button = <Tooltip title={tooltip}>
      {button}
    </Tooltip>
  }

  if (clipboard) {
    button = <CopyToClipboard
      text={clipboard} onCopy={() => null}
    >
      <div onClick={e => e.stopPropagation()}>
        {button}
      </div>
    </CopyToClipboard>
  }

  return <div className={classes.root}>
    <div>{children}</div>
    {button}
  </div>
}

WithButton.propTypes = {
  children: PropTypes.oneOfType([
    PropTypes.arrayOf(PropTypes.node),
    PropTypes.node
  ]),
  button: PropTypes.node,
  icon: PropTypes.node,
  tooltip: PropTypes.string,
  onClick: PropTypes.func,
  clipboard: PropTypes.string
}
