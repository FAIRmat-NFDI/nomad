// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import PropTypes from 'prop-types'
import { Tooltip } from '@material-ui/core'
import PublishedIcon from '@material-ui/icons/Public'
import PrivateIcon from '@material-ui/icons/AccountCircle'
import SharedIcon from '@material-ui/icons/SupervisedUserCircle'
import VisibleIcon from '@material-ui/icons/Visibility'
import NotVisibleIcon from '@material-ui/icons/VisibilityOff'
import { isUploadVisibleForAll } from '../../utils'

/**
 * Used to display the status of an Upload. Can work both with upload data and
 * entry data which have different data models.
 */
const UploadStatusIcon = React.memo(({data, user, ...props}) => {
  const coauthors = data?.coauthors || data?.authors?.map(user => user.user_id)
  const reviewers = data?.reviewers || data?.viewers?.map(user => user.user_id)
  const isVisibleForAll = isUploadVisibleForAll(data)
  const shared = data?.coauthors?.length > 0 || data?.reviewers?.length > 0 || data?.viewers?.length > 1
  const isMainAuthor = user && (data.main_author?.user_id === user.sub || data.main_author === user.sub)
  const isReviewer = user && reviewers?.find(user_id => user_id === user.sub)
  const isCoauthor = user && coauthors?.find(user_id => user_id === user.sub)
  let Icon = isVisibleForAll ? VisibleIcon : shared ? SharedIcon : PrivateIcon

  let tooltip, color, role
  if (!data) {
    tooltip = 'Upload status not available'
    color = 'action'
  } else if (data.published) {
    if (data.with_embargo) {
      color = 'error'
      if (isMainAuthor) {
        tooltip = "Published with embargo by you and only accessible by you, coauthors and reviewers"
      } else if (isCoauthor) {
        tooltip = "Published with embargo and accessible by you as a coauthor"
      } else if (isReviewer) {
        tooltip = "Published with embargo and accessible by you as a reviewer"
      } else {
        Icon = NotVisibleIcon
        if (user) {
          tooltip = "Published with embargo and not accessible by you"
        } else {
          tooltip = "Published with embargo and might become accessible after login"
        }
      }
    } else {
        role = 'published-upload-icon'
        tooltip = "Published and accessible by everyone"
        Icon = PublishedIcon
        color = 'primary'
    }
  } else {
      if (isVisibleForAll) {
        tooltip = "Unpublished but accessible by everyone"
      } else if (isMainAuthor) {
        tooltip = "Unpublished, accessible only by you"
      } else if (isCoauthor) {
        tooltip = "Unpublished, accessible by you as a coauthor"
      } else if (isReviewer) {
        tooltip = "Unpublished, accessible by you as a reviewer"
      } else {
        tooltip = "Unpublished"
      }
      color = 'error'
  }

  return <Tooltip title={tooltip}>
      <Icon color={color} role={role} {...props} />
  </Tooltip>
})
UploadStatusIcon.propTypes = {
  data: PropTypes.object, // The upload/entry data
  user: PropTypes.object // The user object from API
}

export default UploadStatusIcon
