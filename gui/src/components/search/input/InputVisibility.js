// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import InputRadio from './InputRadio'
import { useApi } from '../../api'

const InputVisibility = React.memo(() => {
  const {api} = useApi()
  const authenticated = api?.keycloak?.authenticated

  return <InputRadio
      quantity="visibility"
      label="Visibility"
      initialValue={authenticated ? 'visible' : 'public'}
      options={{
        all: {label: 'All', disabled: !authenticated, tooltip: 'Consider all entries.'},
        public: {label: 'Public', disabled: false, tooltip: 'Consider all entries that can be publically downloaded, i.e. only published entries without embargo.'},
        visible: {label: 'Visible', disabled: !authenticated, tooltip: 'Consider all entries that are visible to you. This includes entries with embargo or unpublished entries that belong to you or are shared with you.'},
        shared: {label: 'Shared', disabled: !authenticated, tooltip: 'Only consider entries that belong to you or are shared with you.'},
        user: {label: 'User', disabled: !authenticated, tooltip: 'Only consider entries that belong to you.'},
        staging: {label: 'Unpublished', disabled: !authenticated, tooltip: 'Only search through unpublished entries.'}
      }}
    />
})

InputVisibility.propTypes = {}

export default InputVisibility
