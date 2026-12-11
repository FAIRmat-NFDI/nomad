// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import React, {useState, useEffect, useMemo, useCallback} from 'react'
import PropTypes from 'prop-types'
import assert from 'assert'
import { set, get, isNil, isArray, isPlainObject, has, capitalize} from 'lodash'
import { useTheme } from '@material-ui/core/styles'
import Plot from '../plotting/Plot'
import { PropertyItem, PropertySubGrid } from '../entry/properties/PropertyCard'
import { getLocation } from '../../utils'
import { Quantity } from '../units/Quantity'
import { Unit } from '../units/Unit'
import { useUnitContext } from '../units/UnitContext'
import { ErrorHandler, withErrorHandler } from '../ErrorHandler'
import { getLineStyles } from '../plotting/common'

const timeUnit = new Unit('second')
const distanceUnit = new Unit('meter')
export const rgPath = ['results', 'properties', 'structural', 'radius_of_gyration']
export const rgError = 'Could not load radius of gyration data.'

/**
 * Creates plots for a set of radii of gyration (Rgs). The
 * different types of rgs (molecular, atomic, etc.) get their own subtitle and
 * all Rgs (regardless of label) are plotted in the same graph.
 */
const RadiusOfGyration = React.memo(({
  rg,
  className,
  'data-testid': testID
}) => {
  const theme = useTheme()
  const [finalData, setFinalData] = useState(rg)
  const [finalLayout, setFinalLayout] = useState()
  const {units} = useUnitContext()

  // Check that the data is valid. Otherwise raise an exception.
  assert(isPlainObject(rg), 'Invalid radius of gyration data provided.')

  // Side effect that runs when the data that is displayed should change. By
  // running all this heavy stuff within useEffect (instead of e.g. useMemo),
  // the first render containing the placeholders etc. can be done as fast as
  // possible.
  useEffect(() => {
    // Loop through different types
    const tracesAll = {}
    const layoutAll = {}
    for (const [type, values] of Object.entries(rg)) {
      const path = [type]
      if (isNil(values)) {
        set(tracesAll, path, undefined)
        set(layoutAll, path, undefined)
        continue
      }
      if (values === false) {
        set(tracesAll, path, false)
        continue
      }

      let i = 0
      const traces = [[], []]
      const lineStyles = getLineStyles(values.length, theme)
      const layout = []
      layout.push({
        showlegend: true,
        legend: {
          x: 1,
          y: 1,
          xanchor: 'right'
        },
        xaxis: {
          title: {
            text: `Time (${timeUnit.toSystem(units).label()})`
          },
          autorange: true,
          zeroline: false
        },
        yaxis: {
          title: {
            text: `Rg (${distanceUnit.toSystem(units).label()})`
          },
          autorange: true,
          zeroline: false
        }
      })
      layout.push({
        showlegend: true,
        legend: {
          x: 1,
          y: 1,
          xanchor: 'right'
        },
        yaxis: {
          title: 'Occurrence (%)',
          autorange: true,
          zeroline: false
        },
        xaxis: {
          title: {
            text: `Rg (${distanceUnit.toSystem(units).label()})`
          },
          autorange: true,
          zeroline: false
        }
      })

      for (const value of values) {
        assert(isArray(value?.time), `Radius of gyration was expecting an array of times, but instead got: ${rg?.time}`)
        assert(isArray(value?.value), `Radius of gyration was expecting an array of values, but instead got: ${rg?.value}`)
        const t = new Quantity(value?.time, timeUnit).toSystem(units).value()
        const val = new Quantity(value?.value, distanceUnit).toSystem(units).value()

        traces[0].push({
          x: t,
          y: val,
          name: `${value?.label}`,
          type: 'scatter',
          showlegend: true,
          line: lineStyles[i]
        })

        traces[1].push({
          x: val,
          name: `${value?.label}`,
          type: 'histogram',
          histnorm: 'percent',
          showlegend: true,
          line: lineStyles[i]
        })
        ++i
      }
      set(tracesAll, path, traces)
      set(layoutAll, path, layout)
    }
    setFinalData(tracesAll)
    setFinalLayout(layoutAll)
  }, [rg, units, theme])

  const plots = useMemo(() => {
    const plots = []
    finalData && Object.entries(finalData).forEach(([type, values]) => {
      const title = `${capitalize(type)} radii of gyration`
      plots.push(
        <ErrorHandler message={`Could not load ${title.toLowerCase()}`} key={type}>
          <PropertyItem xs={12} title={title} height="auto" key={type}>
            <PropertySubGrid>
              <PropertyItem xs={12} height="300px">
                <Plot
                  data={values && values?.[0]}
                  layout={finalLayout?.[type]?.[0]}
                  floatTitle={title}
                  fixedMargins={true}
                  className={className}
                  data-testid={`${testID}-${type.toLowerCase()}-0`}
                />
              </PropertyItem>
              <PropertyItem xs={12} height="300px">
                <Plot
                  data={values && values?.[1]}
                  layout={finalLayout?.[type]?.[1]}
                  floatTitle={title}
                  fixedMargins={true}
                  className={className}
                  data-testid={`${testID}-${type.toLowerCase()}-1`}
                />
              </PropertyItem>
            </PropertySubGrid>
          </PropertyItem>
        </ErrorHandler>
      )
    })
    return plots
  }, [className, finalData, finalLayout, testID])

  return plots
})

const rgPlotShape = PropTypes.oneOfType([
  PropTypes.shape({
    time: PropTypes.arrayOf(PropTypes.number),
    value: PropTypes.arrayOf(PropTypes.number)
  }),
  PropTypes.oneOf([false, undefined])
])
const rgLabelShape = PropTypes.arrayOf(rgPlotShape)
const rgShape = PropTypes.objectOf(rgLabelShape)

RadiusOfGyration.propTypes = {
  rg: rgShape,
  className: PropTypes.string,
  'data-testid': PropTypes.string
}

RadiusOfGyration.defaultProps = {
  'data-testid': 'radius-of-gyration'
}

export default withErrorHandler(rgError)(RadiusOfGyration)

/**
 * Returns the plots for all radii of gyration that are contained in
 * the given archive.
 */
const RadiiOfGyrationRaw = React.memo(({
  index,
  archive
}) => {
  const fromEntry = useCallback((index, archive) => {
    let rgAll = {}
    const urlPrefix = `${getLocation()}/data`
    const rgIndex = get(index, rgPath)

    // No data
    if (!rgIndex) return rgAll

    // Load the basic information from the index.
    rgIndex.forEach((rg, i) => {
      set(rgAll, [rg.kind], undefined)
    })

    // Still loading archive but the amount of plots is already known
    if (!archive) return rgAll

    // Full data ready
    rgAll = {}
    rgIndex.forEach((rg, i) => {
      const kind = rg.kind
      if (!has(rgAll, kind)) {
        rgAll[kind] = []
      }
      const rgArchive = get(archive, rgPath)?.[i]
      rgAll[kind].push({
        ...rg,
        ...rgArchive,
        archiveUrl: `${urlPrefix}/${rgPath.join('/')}:${i}`
      })
    })
    return rgAll
  }, [])
  const rg = fromEntry(index, archive)

  return <RadiusOfGyration rg={rg} />
})

RadiiOfGyrationRaw.propTypes = {
  index: PropTypes.object,
  archive: PropTypes.object
}

export const RadiiOfGyration = withErrorHandler(rgError)(RadiiOfGyrationRaw)
