// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React, { useCallback, useState } from 'react'
import PropTypes from 'prop-types'
import { Button, Dialog, DialogActions, DialogContent, DialogTitle, Link } from '@material-ui/core'

/** A link that opens a simple help/explanation dialog */
const DialogLink = React.memo(function DialogLink(props) {
  const {title, text, linkProps, children, ...dialogProps} = props
  const [open, setOpen] = useState(false)

  const handleClick = useCallback(() => {
    setOpen(true)
  }, [setOpen])

  const handleClose = useCallback(() => {
    setOpen(false)
  }, [setOpen])

  return (
    <React.Fragment>
      <Dialog open={open} onClose={handleClose} {...dialogProps}>
        <DialogTitle>{title}</DialogTitle>
        <DialogContent>
          {children}
        </DialogContent>
        <DialogActions>
          <Button color="primary" onClick={handleClose}>close</Button>
        </DialogActions>
      </Dialog>
      <Link onClick={handleClick} href="#" {...linkProps}>
        {text}
      </Link>
    </React.Fragment>
  )
})
DialogLink.propTypes = {
  /** The dialog title. */
  title: PropTypes.string.isRequired,
  /** The text to render the link. */
  text: PropTypes.string.isRequired,
  /** The dialog contents. */
  children: PropTypes.oneOfType([
    PropTypes.arrayOf(PropTypes.node),
    PropTypes.node
  ]),
  /** Additional optional dialog props. */
  linkProps: PropTypes.object
  /** Other props are forwarded to the dialog compotnent. */
}

export default DialogLink
