// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import { getScaler } from './common'

describe('test getScaler', () => {
  test.each([
    ['linear scale', 'linear', [0, 1], [0, 1], [[0, 0], [1, 1]]],
    ['log scale', 'log', [0, 1000], [0, 1], [[0, 0], [1, 0], [10, 1 / 3], [100, 2 / 3], [1000, 1]]]
  ]
  )('%s', async (name, type, domain, range, values) => {
    const scaler = getScaler(type, domain, range)
    for (const [a, b] of values) {
        expect(scaler(a)).toBeCloseTo(b, 10)
    }
  })
})
