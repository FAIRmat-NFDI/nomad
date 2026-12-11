// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import { waitFor } from '@testing-library/dom'
import { blockConsoleOutput, expectNoConsoleOutput, filteredConsoleOutput, consoleSpies, render, screen, within } from '../conftest.spec'
import { checkLanes, navigateTo, selectItemAndWaitForRender, getLane, TestAdaptor, browserTree } from './conftest.spec'
import Browser, { laneErrorBoundryMessage } from './Browser'

test('Test browser lane error boundry', async () => {
  blockConsoleOutput()

  try {
    const browserConfig = { browserTree, rootTitle: 'Root title' }
    const adaptor = new TestAdaptor('', browserConfig.rootTitle)
    render(<Browser adaptor={adaptor} />)

    await waitFor(() => {
      expect(screen.getByText(browserConfig.rootTitle)).toBeVisible()
    })
    await checkLanes('', browserConfig)
    await navigateTo('dir1', browserConfig)
    await navigateTo('dir1/success', browserConfig)
    expectNoConsoleOutput()
    // Call lane which fails to render
    await expect(selectItemAndWaitForRender(1, 'fail')).rejects.toThrow()
    expect(within(getLane(2)).queryByText(laneErrorBoundryMessage)).not.toBeNull()
    expect(filteredConsoleOutput().length).not.toBe(0)
  } finally {
    consoleSpies.logSpy.mockRestore()
    consoleSpies.errorSpy.mockRestore()
  }
})
