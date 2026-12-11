// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import userEvent from '@testing-library/user-event'
import { render, screen } from '../../conftest.spec'
import { InputJMESPath } from './InputMetainfo'
import { SearchContext } from '../SearchContext'
import { defaultApp } from '../../../defaultApp'
import { DType } from '../../../utils'

test.each([
  ['filter exists', 'results.material.n_elements', null],
  ['filter does not exist', 'not.present', "The quantity \"not.present\" is not available."],
  ['valid jmespath', 'results.material.n_elements[0]', null],
  ['invalid jmespath', 'results.material.n_elements[0', 'Invalid JMESPath query, please check your syntax.']
])('%s', async (name, input, error) => {
  const onErrorMock = jest.fn()
  const onAcceptMock = jest.fn()
  const onChangeMock = jest.fn()
  render(
    <SearchContext
        resource={defaultApp.resource}
        initialPagination={defaultApp.pagination}
        initialColumns={defaultApp.columns}
        initialRows={defaultApp.rows}
        initialSearchQuantities={defaultApp?.search_quantities}
        initialMenu={defaultApp?.menu}
        initialFiltersLocked={defaultApp.filters_locked}
        initialDashboard={defaultApp?.dashboard}
        initialSearchSyntaxes={defaultApp?.search_syntaxes}
    >
        <InputJMESPath
          value={input}
          onAccept={onAcceptMock}
          onError={onErrorMock}
          onChange={onChangeMock}
          dtypes={new Set([DType.String, DType.Int])}
        />
    </SearchContext>
  )
  const textInput = screen.getByRole('textbox')
  await userEvent.type(textInput, '{Enter}')
  if (error) {
    expect(onErrorMock).toHaveBeenCalledWith(error)
  } else {
    expect(onAcceptMock).toHaveBeenCalledWith(input, undefined)
  }
})
