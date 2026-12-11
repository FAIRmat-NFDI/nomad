// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import { Metainfo } from './metainfo'
import { systemMetainfoUrl } from '../../utils'

async function createMetainfo(data, parent, url = systemMetainfoUrl) {
  data._url = url
  data._metainfo = new Metainfo(parent, data, null, {}, {})
  return await data._metainfo._result
}

test('metainfo initializes correctly', async () => {
  const data = ({
    packages: [
      {
        name: 'testPackage',
        section_definitions: [
          {
            name: 'TestSection',
            base_sections: [
              '/packages/0/section_definitions/1'
            ],
            quantities: [
              {
                name: 'testQuantity',
                type: { type_kind: 'python', type_data: 'str' }
              }
            ]
          },
          {
            name: 'TestBaseSection',
            quantities: [
              {
                name: 'baseSectionQuantity',
                type: { type_kind: 'python', type_data: 'str' }
              }
            ]
          }
        ]
      }
    ]
  })

  const metainfo = await createMetainfo(data)

  expect(typeof metainfo).toBe('object')
  const defsByName = await metainfo.getDefsByName()
  expect(defsByName.TestSection.length).toBe(1)
  expect(defsByName.TestSection[0]._allBaseSections.length).toBe(1)
  expect(defsByName.TestSection[0]._allProperties.length).toBe(2)
  expect(defsByName.TestSection[0]._properties.testQuantity.name).toBe('testQuantity')
  expect(defsByName.TestSection[0]._properties.baseSectionQuantity.name).toBe('baseSectionQuantity')
})

test('entry schema resolves a section without the package name', async () => {
  const metainfo = await createMetainfo(
    {
      definitions: {
        m_def: 'entry_id:builtin-package.Package',
        name: 'TestPackage',
        section_definitions: [{
          m_def: 'entry_id:builtin-package.Section',
          name: 'TestSection',
          quantities: [{
            m_def: 'entry_id:builtin-package.Quantity',
            name: 'value',
            type: {type_kind: 'python', type_data: 'str'}
          }]
        }]
      }
    },
    undefined,
    'http://localhost/api/uploads/upload/archive/schema-entry#/definitions'
  )

  const section = metainfo.getDefByQualifiedName('TestSection')
  expect(section?.name).toBe('TestSection')
  expect(section?._properties.value.name).toBe('value')
})

// TODO: more tests. How to test resolving?
