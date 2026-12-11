import { hasUnauthenticatedScope } from '../config'

export function canReadRawFiles(isAuthenticated, resourceScope = 'projects:read') {
  return Boolean(isAuthenticated) ||
    (hasUnauthenticatedScope(resourceScope) && hasUnauthenticatedScope('files:read'))
}

export function isFileAccessDenied(error) {
  const status = error?.status ?? error?.response?.status
  return status === 401 || status === 403
}
