// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React, { useRef, useState } from 'react'
import PropTypes from 'prop-types'
import { Button, Dialog, DialogActions, DialogContent, DialogTitle, makeStyles } from '@material-ui/core'
import InfiniteScroll from 'react-infinite-scroller'

const useFilePreviewStyles = makeStyles(theme => ({
  contents: {
    width: '85%',
    overflowX: 'auto',
    color: theme.palette.primary.contrastText,
    backgroundColor: theme.palette.primary.dark,
    marginTop: theme.spacing(1),
    padding: '3px 6px',
    fontFamily: 'Consolas, "Liberation Mono", Menlo, Courier, monospace',
    fontSize: 12
  }
}))

export default function FilePreview({uploadId, path, onClose}) {
  const scrollRef = useRef()
  const [content] = useState(null)
  const classes = useFilePreviewStyles()

  return <Dialog open onClose={onClose}>
    <DialogTitle>File preview: {path}</DialogTitle>
    <DialogContent ref={scrollRef}>
      <InfiniteScroll
        className={classes.fileContents}
        pageStart={0}
        loadMore={() => console.log('### load more')}
        hasMore={false}
        useWindow={false}
        getScrollParent={() => scrollRef.current}
      >
        <pre style={{margin: 0}}>
          {`${content}`}
          &nbsp;
        </pre>
      </InfiniteScroll>
    </DialogContent>
    <DialogActions>
      <Button onClick={onClose} color="primary">
        Cancel
      </Button>
    </DialogActions>
  </Dialog>
}

FilePreview.propTypes = {
  uploadId: PropTypes.string.isRequired,
  path: PropTypes.string.isRequired,
  onClose: PropTypes.func
}
