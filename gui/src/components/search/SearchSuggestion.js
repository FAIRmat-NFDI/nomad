// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

/**
 * Represents a suggestable option in the search bar. In TypeScript this would
 * be an interface.
 */
export class SearchSuggestion {
  input
  type
  history

  constructor(param) {
    this.input = param.input
    this.type = param.type
    this.history = param.history
    this.key = `${this.input}-${this.type}`
  }
}

/**
 * Enum for types of suggestions. In TypeScript this would be an Enum.
 */
export const SuggestionType = {
  Freetext: 'free_text',
  Equality: 'equality',
  RangeHalfBounded: 'range_half_bounded',
  RangeBounded: 'range_bounded',
  Existence: 'existence',
  Name: 'name'
}
