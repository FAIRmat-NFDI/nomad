// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import { createBrowserHistory } from 'history'
export default createBrowserHistory({basename: process.env.PUBLIC_URL})
