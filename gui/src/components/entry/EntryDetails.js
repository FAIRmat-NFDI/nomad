// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import PropTypes from 'prop-types'
import Quantity from '../Quantity'
import { Formula } from './properties/MaterialCard'
import { Tooltip, IconButton, Box } from '@material-ui/core'
import { EntryButton } from '../nav/Routes'
import DetailsIcon from '@material-ui/icons/ArrowForward'
import { makeStyles } from '@material-ui/core/styles'

export const MethodMetadata = React.memo(({data}) => {
  const methodQuantities = []
  const addMethodQuantities = (obj, parentKey, hidden = []) => {
    const children = {}
    Object.keys(obj).forEach(key => {
      if (hidden.includes(key)) {
        return
      }
      const value = obj[key]
      if (Array.isArray(value) || typeof value === 'string') {
        if (value.length > 0) {
          methodQuantities.push({quantity: `${parentKey}.${key}`})
        }
      } else if (value instanceof Object) {
        children[key] = value
      }
    })
    Object.keys(children).forEach(key => addMethodQuantities(children[key], `${parentKey}.${key}`))
  }
  if (data?.results?.method) {
    addMethodQuantities(data.results.method, 'results.method')
  }
  if (data?.results?.eln) {
    addMethodQuantities(data.results.eln, 'results.eln', ['names', 'sections', 'descriptions'])
  }

  methodQuantities.push({quantity: 'entry_type'})
  methodQuantities.push({quantity: 'entry_name'})

  return <Quantity flex>
    {methodQuantities.map(({...quantityProps}) => (
      <Quantity
        key={quantityProps.quantity}
        {...quantityProps}
        noWrap
        data={data}
        hideIfUnavailable
      />
    ))}
  </Quantity>
})
MethodMetadata.propTypes = {
  data: PropTypes.object
}

export const DomainMetadata = React.memo(({data}) => {
  return <>
    <Quantity flex>
      <Formula data={data} />
    </Quantity>
    <MethodMetadata data={data} />
  </>
})
DomainMetadata.propTypes = {
  data: PropTypes.object
}

export const UserMetadata = React.memo(({data}) => {
  return (
    <div>
      <Quantity quantity='comment' data={data} />
      <Quantity quantity='references' data={data}/>
      <Quantity quantity='authors' data={data}/>
      <Quantity quantity='datasets' data={data}/>
    </div>
  )
})
UserMetadata.propTypes = {
  data: PropTypes.object.isRequired
}

export const EntryIds = React.memo(({data}) => {
  return (
    <div>
      <Quantity column >
        {/* <Quantity quantity="pid" label='PID' placeholder="not yet assigned" noWrap data={data} withClipboard /> */}
        <Quantity quantity="entry_id" noWrap withClipboard data={data} />
        <Quantity quantity="raw_id" noWrap withClipboard data={data} />
        <Quantity quantity="external_id" noWrap withClipboard data={data} />
        <Quantity quantity="mainfile" noWrap ellipsisFront data={data} withClipboard />
        <Quantity quantity="upload_id" data={data}/>
      </Quantity>
    </div>
  )
})
EntryIds.propTypes = {
  data: PropTypes.object.isRequired
}

export const VisitEntryAction = React.memo(({data, ...props}) => {
  // The visit button is hidden if the entry is still processing.
  if (data.process_running) {
    return null
  }

  // The exit transition is disabled for this tooltip because this button causes
  // a navigation that does not fully remove the button from the DOM (the page
  // is cached and a new page is shown immediately). If the exit transition is
  // left on, the button can flicker on the new page.
  return <Tooltip
    TransitionProps={{exit: false}}
    title="Go to the entry page"
  >
    <EntryButton
      {...props}
      entryId={data.entry_id}
    />
  </Tooltip>
})
VisitEntryAction.propTypes = {
  data: PropTypes.object.isRequired
}

export const EntryRowActions = React.memo((props) => {
  return <Box display={'flex'} flexBasis={'auto'} justifyContent={'flex-end'}>
    <VisitEntryAction {...props} component={IconButton}><DetailsIcon/></VisitEntryAction>
  </Box>
})

const useEntryDetailsStyles = makeStyles(theme => ({
  entryDetails: {
    paddingTop: theme.spacing(2),
    paddingLeft: theme.spacing(4),
    paddingRight: theme.spacing(4)
  },
  entryDetailsContents: {
    display: 'flex',
    width: '100%',
    margin: '0'
  },
  entryDetailsRow: {
    paddingRight: theme.spacing(3)
  },
  entryDetailsActions: {
    display: 'flex',
    flexBasis: 'auto',
    flexGrow: 0,
    flexShrink: 0,
    justifyContent: 'flex-end',
    marginBottom: theme.spacing(1),
    marginTop: theme.spacing(2)
  }
}))

export const EntryDetails = React.memo(({data}) => {
  const classes = useEntryDetailsStyles()

  return (
    <div className={classes.entryDetails}>
      <div className={classes.entryDetailsContents}>
        <div className={classes.entryDetailsRow}>
          <DomainMetadata data={data} />
        </div>

        <div className={classes.entryDetailsRow} style={{flexGrow: 1, minWidth: 'fit-content'}}>
          <Quantity className={classes.entryDetailsRow} column>
            <Quantity quantity='comment' data={data} />
            <Quantity quantity='references' data={data} />
            <Quantity quantity='authors' data={data} />
            <Quantity quantity='datasets' data={data} />
          </Quantity>
        </div>

        <div className={classes.entryDetailsRow} style={{maxWidth: '33%', paddingRight: 0}}>
          <Quantity column >
            <Quantity quantity="entry_id" data={data} />
            <Quantity quantity="mainfile" data={data} />
            <Quantity quantity="upload_id" data={data} />
            <Quantity quantity="raw_id" data={data} />
            <Quantity quantity="external_id" data={data} />
          </Quantity>
        </div>
      </div>

      <div className={classes.entryDetailsActions}>
        <VisitEntryAction color="primary" data={data}>
          Go to the entry page
        </VisitEntryAction>
      </div>
    </div>
  )
})
EntryDetails.propTypes = {
  data: PropTypes.object.isRequired
}

export default EntryDetails
