// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import Cookies from 'universal-cookie'
import { apiBase } from '../config'
import { refreshBrowserAuth, syncAuthorizationCookie } from './api'

jest.mock('universal-cookie', () => jest.fn())

const currentPath = apiBase.startsWith('/') ? apiBase : new URL(apiBase).pathname

describe('refreshBrowserAuth', () => {
  const set = jest.fn()
  const remove = jest.fn()

  beforeEach(() => {
    Cookies.mockImplementation(() => ({set, remove}))
    jest.clearAllMocks()
  })

  it('refreshes the token and synchronizes the navigation cookie', async () => {
    const keycloak = {
      authenticated: true,
      token: 'old-token',
      tokenParsed: {exp: 100},
      timeSkew: 0,
      updateToken: jest.fn().mockImplementation(async () => {
        keycloak.token = 'fresh-token'
        keycloak.tokenParsed = {exp: 200}
      })
    }

    await refreshBrowserAuth(keycloak)

    expect(keycloak.updateToken).toHaveBeenCalledWith(30)
    expect(set).toHaveBeenCalledWith(
      'Authorization',
      'Bearer fresh-token',
      expect.objectContaining({sameSite: 'strict'})
    )
  })

  it('does not create a cookie when refreshing fails', async () => {
    const keycloak = {
      authenticated: true,
      updateToken: jest.fn().mockRejectedValue(new Error('refresh failed'))
    }

    await expect(refreshBrowserAuth(keycloak)).rejects.toThrow('refresh failed')
    expect(set).not.toHaveBeenCalled()
  })

  it('clears cookies stranded at ancestor deployment paths while authenticated', () => {
    const keycloak = {
      authenticated: true,
      token: 'fresh-token',
      tokenParsed: {exp: 200},
      timeSkew: 0
    }

    syncAuthorizationCookie(keycloak)

    expect(set).toHaveBeenCalledWith(
      'Authorization',
      'Bearer fresh-token',
      expect.objectContaining({path: currentPath, sameSite: 'strict'})
    )
    expect(remove).toHaveBeenCalledWith('Authorization', {path: '/'})
    expect(remove).not.toHaveBeenCalledWith('Authorization', {path: currentPath})
  })

  it('leaves anonymous browser navigations unchanged', async () => {
    const keycloak = {
      authenticated: false,
      updateToken: jest.fn()
    }

    await refreshBrowserAuth(keycloak)

    expect(keycloak.updateToken).not.toHaveBeenCalled()
    expect(set).not.toHaveBeenCalled()
  })
})
