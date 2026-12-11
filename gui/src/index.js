// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import './index.css'
import '@fontsource/titillium-web/400.css'
import '@fontsource/titillium-web/600.css'
import './wdyr'
import 'react-app-polyfill/ie11'
import 'react-app-polyfill/stable'
import React from 'react'
import ReactDOM from 'react-dom'
import '../node_modules/react-grid-layout/css/styles.css'
import '../node_modules/react-resizable/css/styles.css'
import App from './components/App'
import '@fontsource/material-icons'

ReactDOM.render(<App />, document.getElementById('root'))
