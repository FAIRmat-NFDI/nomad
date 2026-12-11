// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import {isNumber, isArray} from 'lodash'
import {Unit} from './Unit'
import {mapDeep} from '../../utils'

/**
 * Class for persisting persisting a numeric value together with unit
 * information.
 */
export class Quantity {
  /**
   * @param {number | n-dimensional array of numbers} value Numeric value. See
   * also the argument 'normalized'.
   * @param {str | Unit} unit Unit for the quantity.
   * @param {boolean} normalized Whether the given numeric value is already
   * normalized to base units.
   */
  constructor(value, unit, normalized = false) {
    this.unit = unit ? new Unit(unit) : new Unit('dimensionless')
    if (!isNumber(value) && !isArray(value)) {
      throw Error('Please provide the value for a Quantity as a number, or as a multidimensional array of numbers.')
    }

    // This attribute stores the quantity value in 'normalized' form that is
    // given in the base units (=SI). This value should only be determined once
    // during initialization and all calls to value() will then lazily determine
    // the value in the currently set units. This avoids 'drift' in the value
    // caused by several consecutive changes of the units.
    this.normalized_value = normalized ? value : this.normalize(value)
  }

  /**
   * Get value in current units.
   * @returns The numeric value in the currently set units.
   */
  value() {
    return this.denormalize(this.normalized_value)
  }

  /**
   * Convert value from currently set units to base units.
   * @param {n-dimensional array} value Value in currently set units.
   * @returns Value in base units.
   */
  normalize(values) {
    // Pre-calculate coefficients for currently set units. This speeds up
    // conversion for large arrays.
    const unit = this.unit.mathjsUnit
    const ignoreOffset = unit._isDerived()
    const coefficients = this.conversion_coefficients()

    return mapDeep(values, (value) => {
      if (value === null || value === undefined) {
        return value
      }

      let result = value
      for (let i = 0; i < unit.units.length; i++) {
        const unitDef = unit.units[i]
        const unitOffset = unitDef.unit.offset
        const variable = (ignoreOffset || unitDef.delta)
          ? result
          : result + unitOffset
        result = variable * coefficients[i]
      }
      return result
    })
  }

  /**
   * Convert value from base units to currently set units.
   * @param {n-dimensional array} value Value in base units.
   * @returns Value in currently set units.
   */
  denormalize(values) {
    // Pre-calculate coefficients for currently set units. This speeds up
    // conversion for large arrays.
    const unit = this.unit.mathjsUnit
    const ignoreOffset = unit._isDerived()
    const coefficients = this.conversion_coefficients()

    return mapDeep(values, (value) => {
      if (value === null || value === undefined) {
        return value
      }

      let result = value
      for (let i = 0; i < unit.units.length; i++) {
        const unitDef = unit.units[i]
        const unitOffset = unitDef.unit.offset
        result = (ignoreOffset || unitDef.delta)
          ? result / coefficients[i]
          : result / coefficients[i] - unitOffset
      }
      return result
    })
  }

  /**
   * Used for recalculating the normalized value when the unit is changing from
   * a delta unit to a non-delta unit or vice versa.
   *
   * @param {*} unit New unit
   */
  renormalize(unit) {
    // Determine if current and target units have delta values.
    const sourceHasDelta = this.unit.mathjsUnit.units.some(u => u.delta)
    const targetHasDelta = unit.mathjsUnit.units.some(u => u.delta)

    if (sourceHasDelta !== targetHasDelta) {
      // Helper to clone a mathjs unit and unset delta flags.
      const cloneAndUnsetDelta = (mathjsUnit) => {
        const cloned = mathjsUnit.clone()
        cloned.units.forEach(u => {
          u.delta = false
        })
        return new Unit(cloned).toSI()
      }

      let fromUnit, toUnit
      if (sourceHasDelta && !targetHasDelta) {
        // Converting from delta to regular: remove delta from the source unit.
        fromUnit = cloneAndUnsetDelta(this.unit.mathjsUnit)
        toUnit = unit
      } else if (!sourceHasDelta && targetHasDelta) {
        // Converting from regular to delta: remove delta from the target unit.
        fromUnit = this.unit
        toUnit = cloneAndUnsetDelta(unit.mathjsUnit)
      }

      const offset = new Quantity(0, fromUnit).to(toUnit).value()
      this.normalized_value = mapDeep(this.normalized_value, (value) => {
        return (value === null || value === undefined) ? value : value - offset
      })
    }
  }

  /**
   * Returns a set of conversion coefficients based on the currently set units.
   * @returns Array of conversion coefficients, one for each unit that is present.
   */
  conversion_coefficients() {
    const unit = this.unit.mathjsUnit
    const coefficients = []
    for (let i = 0; i < unit.units.length; i++) {
      const unitDef = unit.units[i]
      const unitValue = unitDef.unit.value
      const unitPrefixValue = unitDef.prefix.value
      const unitPower = unitDef.power
      coefficients.push((Math.pow(unitValue * unitPrefixValue, unitPower)))
    }
    return coefficients
  }

  label() {
    return this.unit.label()
  }

  dimension(base = false) {
    return this.unit.dimension(base)
  }

  to(unit) {
    const unitObj = new Unit(unit)
    this.renormalize(unitObj)
    return new Quantity(this.normalized_value, this.unit.to(unitObj), true)
  }

  toSI() {
    return new Quantity(this.normalized_value, this.unit.toSI(), true)
  }

  toSystem(system) {
    return new Quantity(this.normalized_value, this.unit.toSystem(system), true)
  }

  /**
   * Checks if the given Quantity is equal to this one.
   * @param {Quantity} quantity Quantity to compare to
   * @returns boolean Whether quantities are equal
    */
  equal(quantity) {
    if (quantity instanceof Quantity) {
      return this.normalized_value === quantity.normalized_value && this.unit.equalBase(quantity.unit)
    } else {
      throw Error('The given value is not an instance of Quantity.')
    }
  }
}
