// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React from 'react'
import PropTypes from 'prop-types'
import { List, Divider } from '@material-ui/core'
import NorthTool from './NorthTool'
import { useTools } from './NorthPage'

const NorthLaunchButton = React.memo(function NorthLaunchButton({tools, ...props}) {
  tools = tools || []
  const northTools = useTools()
  const toolsData = Object.keys(northTools)
    .filter(tool => tools.includes(tool))
    .map(key => ({
      name: northTools[key].id_url_safe,
      title: northTools[key].north_tool.display_name,
      ...northTools[key].north_tool
    }))

  if (toolsData.length === 0) {
    return null
  }

  return (
    <List>
      {toolsData
        .map((tool, index) => (
          <div key={tool.name}>
            <NorthTool tool={tool} {...props} />
            {index !== Object.keys(toolsData).length - 1 && <Divider/>}
          </div>
        ))}
    </List>
  )
})
NorthLaunchButton.propTypes = {
  tools: PropTypes.arrayOf(PropTypes.string)
}

export default NorthLaunchButton
