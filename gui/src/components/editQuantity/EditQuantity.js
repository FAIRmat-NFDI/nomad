// SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
//
// SPDX-License-Identifier: Apache-2.0

import {DateEditQuantity, DateTimeEditQuantity, TimeEditQuantity} from './DateTimeEditQuantity'
import { StringEditQuantity, URLEditQuantity } from './StringEditQuantity'
import {NumberEditQuantity} from './NumberEditQuantity'
import {EnumEditQuantity} from './EnumEditQuantity'
import {AutocompleteEditQuantity} from './AutocompleteEditQuantity'
import {BoolEditQuantity} from './BoolEditQuantity'
import {ActionEditQuantity} from './ActionEditQuantity'
import FileEditQuantity from './FileEditQuantity'
import RichTextEditQuantity from './RichTextEditQuantity'
import ReferenceEditQuantity from './ReferenceEditQuantity'
import AuthorEditQuantity from './AuthorEditQuantity'
import { RadioEnumEditQuantity } from './RadioEnumEditQuantity'
import QueryEditQuantity from "./QueryEditQuantity"
import {SliderEditQuantity} from "./SliderEditQuantity"

export const editQuantityComponents = {
  NumberEditQuantity: NumberEditQuantity,
  SliderEditQuantity: SliderEditQuantity,
  StringEditQuantity: StringEditQuantity,
  URLEditQuantity: URLEditQuantity,
  EnumEditQuantity: EnumEditQuantity,
  SelectEnumEditQuantity: EnumEditQuantity,
  RadioEnumEditQuantity: RadioEnumEditQuantity,
  AutocompleteEditQuantity: AutocompleteEditQuantity,
  BoolEditQuantity: BoolEditQuantity,
  ActionEditQuantity: ActionEditQuantity,
  FileEditQuantity: FileEditQuantity,
  DateTimeEditQuantity: DateTimeEditQuantity,
  DateEditQuantity: DateEditQuantity,
  TimeEditQuantity: TimeEditQuantity,
  RichTextEditQuantity: RichTextEditQuantity,
  ReferenceEditQuantity: ReferenceEditQuantity,
  AuthorEditQuantity: AuthorEditQuantity,
  QueryEditQuantity: QueryEditQuantity
}
