// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React, { forwardRef, useCallback, useState } from 'react'
import { Button, IconButton, Dialog, DialogTitle, DialogContent, DialogActions } from '@material-ui/core'
import Markdown from './Markdown'
import PropTypes from 'prop-types'
import HelpIcon from '@material-ui/icons/Help'

export const HelpButton = forwardRef(({heading, content, text, maxWidth, IconProps, children, ...IconButtonProps}, ref) => {
  const [open, setOpen] = useState(false)
  const handleToggleOpen = useCallback(() => {
    setOpen(old => !old)
    IconButtonProps?.onClick?.()
  }, [IconButtonProps])

  return <>
    <IconButton {...IconButtonProps} onClick={handleToggleOpen} ref={ref}>
      {children || <HelpIcon {...IconProps}/>}
    </IconButton>
    <HelpDialog heading={heading} content={content} text={text} open={open} onClose={handleToggleOpen} maxWidth={maxWidth} />
  </>
})

HelpButton.propTypes = {
  heading: PropTypes.string,
  content: PropTypes.string,
  text: PropTypes.string,
  maxWidth: PropTypes.string,
  IconProps: PropTypes.object,
  children: PropTypes.node
}

export const HelpDialog = ({heading, content, text, maxWidth, open, onClose}) => {
  return <Dialog
    maxWidth={maxWidth}
    onClose={onClose}
    open={open}
  >
    <DialogTitle>{heading || 'Help'}</DialogTitle>
    <DialogContent>
      <Markdown text={text}>{content}</Markdown>
    </DialogContent>
    <DialogActions>
      <Button onClick={onClose} color="primary">
        Close
      </Button>
    </DialogActions>
  </Dialog>
}

HelpDialog.propTypes = {
  heading: PropTypes.string,
  content: PropTypes.string,
  text: PropTypes.string,
  maxWidth: PropTypes.string,
  open: PropTypes.bool,
  onClose: PropTypes.func
}
