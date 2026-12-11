import React from 'react'
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { Button } from '@material-ui/core'
import Download from './entry/Download'
import EntryDownloadButton from './entry/EntryDownloadButton'
import FilePreview from './archive/FilePreview'
import FilesBrowser from './uploads/FilesBrowser'

const mockKeycloak = { authenticated: false, login: jest.fn() }
const mockApi = { get: jest.fn() }
const mockRefreshBrowserAuth = jest.fn()
const mockRaiseError = jest.fn()

jest.mock('@react-keycloak/web', () => ({ useKeycloak: () => ({ keycloak: mockKeycloak }) }))
jest.mock('./api', () => ({
  useApi: () => ({ api: mockApi }),
  refreshBrowserAuth: (...args) => mockRefreshBrowserAuth(...args),
  withLoginRequired: component => component
}))
jest.mock('./nav/Routes', () => ({ EntryButton: () => null }))
jest.mock('./errors', () => ({ useErrors: () => ({ raiseError: mockRaiseError }) }))
jest.mock('./archive/Browser', () => ({ useLane: () => ({ containerRef: { current: null } }) }))
jest.mock('./visualization/H5Web', () => () => <div>H5Web viewer</div>)
jest.mock('./visualization/Structure', () => () => null)
jest.mock('react-pdf', () => ({ pdfjs: { GlobalWorkerOptions: {} } }))

describe('Anonymous raw file access', () => {
  const originalScopes = window.nomadEnv.unauthenticatedUserScopes
  const originalLocation = window.location
  const assign = jest.fn()

  beforeEach(() => {
    jest.clearAllMocks()
    window.nomadEnv.unauthenticatedUserScopes = ['projects:read']
    delete window.location
    window.location = { assign }
  })

  afterEach(() => {
    window.nomadEnv.unauthenticatedUserScopes = originalScopes
    window.location = originalLocation
  })

  it('signs in and skips navigation when the deployment excludes files:read', () => {
    render(<Download component={Button} rawFile url="uploads/project/raw/file.txt">
      Download file
    </Download>)

    fireEvent.click(screen.getByRole('button', { name: 'Sign in to download' }))
    expect(mockKeycloak.login).toHaveBeenCalledTimes(1)
    expect(assign).not.toHaveBeenCalled()
  })

  it.each(['projects:read', 'uploads:read'])('navigates directly with %s and files:read', async scope => {
    window.nomadEnv.unauthenticatedUserScopes = [scope, 'files:read']
    render(<Download component={Button} rawFile url="uploads/project/raw/file.txt">
      Download file
    </Download>)

    fireEvent.click(screen.getByRole('button', { name: 'Download file' }))
    await waitFor(() => expect(assign).toHaveBeenCalledWith(
      expect.stringMatching(/\/v1\/uploads\/project\/raw\/file\.txt$/)
    ))
    expect(mockKeycloak.login).not.toHaveBeenCalled()
  })

  it('reports a failed sign-in from the raw entry download menu', async () => {
    window.nomadEnv.unauthenticatedUserScopes = ['files:read', 'projects:read']
    mockKeycloak.login.mockRejectedValueOnce(new Error('Sign-in unavailable'))
    render(<EntryDownloadButton buttonProps={{ 'aria-label': 'Download menu' }} query={{}} />)

    fireEvent.click(screen.getByRole('button', { name: 'Download menu' }))
    fireEvent.click(screen.getByRole('menuitem', { name: 'Sign in to download raw files' }))

    await waitFor(() => expect(mockRaiseError).toHaveBeenCalledWith(
      new Error('Could not start sign in. Please try again.')
    ))
    expect(mockRefreshBrowserAuth).not.toHaveBeenCalled()
    expect(assign).not.toHaveBeenCalled()
  })

  it('prompts for sign-in before making a preview request when restricted', () => {
    render(<FilePreview uploadId="project" path="file.json" size={100} />)

    expect(screen.getByText('Sign in to view this file.')).toBeVisible()
    expect(mockApi.get).not.toHaveBeenCalled()
  })

  it('loads an anonymous preview when the deployment grants files:read', async () => {
    window.nomadEnv.unauthenticatedUserScopes = ['projects:read', 'files:read']
    mockApi.get.mockResolvedValue({ fileContent: 'Public data' })
    render(<FilePreview uploadId="project" path="file.json" size={100} />)

    expect(await screen.findByText(/Public data/)).toBeVisible()
    expect(screen.queryByRole('button', { name: 'Sign in' })).toBeNull()
  })

  it('allows anonymous HDF5 previews via H5Web when files:read is excluded', () => {
    window.nomadEnv.unauthenticatedUserScopes = ['projects:read', 'external_h5grove:read']
    render(<FilePreview uploadId="project" path="data.h5" size={100} />)

    expect(screen.getByText('H5Web viewer')).toBeVisible()
    expect(screen.queryByText('Sign in to view this file.')).toBeNull()
  })

  it('prompts for sign-in in FilesBrowser when files:read is excluded', () => {
    render(<FilesBrowser uploadId="project" />)

    expect(screen.getByText('Sign in to browse files.')).toBeVisible()
    expect(mockApi.get).not.toHaveBeenCalled()
  })

  it.each([401, 403])('prompts for sign-in when a preview returns %s', async status => {
    window.nomadEnv.unauthenticatedUserScopes = ['projects:read', 'files:read']
    mockApi.get.mockRejectedValue(Object.assign(new Error('Access denied'), { status }))
    render(<FilePreview uploadId="project" path="file.json" size={100} />)

    expect(await screen.findByText('Sign in to view this file.')).toBeVisible()
    expect(mockRaiseError).not.toHaveBeenCalled()
  })
})
