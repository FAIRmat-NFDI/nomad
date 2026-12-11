# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

import re
from copy import deepcopy
from typing import Any

import jmespath

from nomad.datamodel.metainfo.annotations import (
    Condition,
    Rule,
    RuleAction,
    Rules,
    UpdateMode,
)


class Transformer:
    def __init__(
        self,
        mapping_dict: dict[str, Rules]
        | Rules
        | Rule
        | dict[str, Any]
        | list[Any]
        | None = None,
        *,
        source: str | None = None,
        target: str | None = None,
        default_value: Any = None,
        conditions: list[Condition] | None = None,
        use_rule: str | None = None,
        update_mode: UpdateMode | None = None,
        action: RuleAction | None = None,
    ):
        if target is not None:
            rule = Rule(
                source=source,
                target=target,
                default_value=default_value,
                conditions=conditions,
                use_rule=use_rule,
                update_mode=update_mode,
                action=action,
            )
            self.mapping_dict = {'default': Rules(name='default', rules={'rule': rule})}
        elif mapping_dict is None:
            self.mapping_dict = {}
        elif isinstance(mapping_dict, Rules):
            name = mapping_dict.name or 'default'
            self.mapping_dict = {name: mapping_dict}
        elif isinstance(mapping_dict, Rule):
            self.mapping_dict = {
                'default': Rules(name='default', rules={'rule': mapping_dict})
            }
        elif isinstance(mapping_dict, dict):
            if mapping_dict and all(
                isinstance(v, Rules) for v in mapping_dict.values()
            ):
                self.mapping_dict = mapping_dict
            elif 'target' in mapping_dict:
                rule = Rule(**mapping_dict)
                self.mapping_dict = {
                    'default': Rules(name='default', rules={'rule': rule})
                }
            elif Transformer._is_rules_dict(mapping_dict):
                rules = Rules(**mapping_dict)
                name = rules.name or 'default'
                self.mapping_dict = {name: rules}
            elif mapping_dict and all(
                isinstance(v, (Rule, dict)) and (isinstance(v, Rule) or 'target' in v)
                for v in mapping_dict.values()
            ):
                rules_dict: dict[str, Rule] = {}
                for k, v in mapping_dict.items():
                    if isinstance(v, Rule):
                        rules_dict[k] = v
                    elif isinstance(v, dict):
                        rules_dict[k] = Rule(**v)
                self.mapping_dict = {'default': Rules(name='default', rules=rules_dict)}
            else:
                self.mapping_dict = {
                    k: Rules.model_validate(v) if Transformer._is_rules_dict(v) else v
                    for k, v in mapping_dict.items()
                }
        elif isinstance(mapping_dict, list):
            rules_dict = {}
            for i, r in enumerate(mapping_dict):
                if isinstance(r, Rule):
                    rules_dict[f'rule_{i}'] = r
                elif isinstance(r, dict):
                    rules_dict[f'rule_{i}'] = Rule(**r)
            self.mapping_dict = {'default': Rules(name='default', rules=rules_dict)}
        else:
            self.mapping_dict = mapping_dict

    @staticmethod
    def _is_rules_dict(value: Any) -> bool:
        """
        Checks whether a plain dict has the shape of a `Rules` object, i.e.
        `{"rules": {"<name>": {"target": ...}, ...}}`.
        """
        if not isinstance(value, dict) or not isinstance(value.get('rules'), dict):
            return False
        return all(
            isinstance(v, Rule) or (isinstance(v, dict) and 'target' in v)
            for v in value['rules'].values()
        )

    @classmethod
    def map(
        cls,
        data: Any,
        source: str | None = None,
        target: str | None = None,
        default_value: Any = None,
        conditions: list[Condition] | None = None,
        use_rule: str | None = None,
        rule: Rule | dict[str, Any] | None = None,
        rules: Rules | dict[str, Any] | list[Any] | None = None,
        target_data: Any = None,
        inplace: bool = False,
        delete_sources: bool = False,
        update_mode: UpdateMode | None = None,
        action: RuleAction | None = None,
    ) -> Any:
        """
        Convenience method to transform data with minimal arguments in a single call.

        Examples:
            Transformer.map(data, source='a.b', target='c.d')
            Transformer.map(data, target='sub_systems[n].m_def', default_value='Element', inplace=True)
            Transformer.map(data, rule={'source': 'a', 'target': 'b'})
            Transformer.map(data, source='data.sub', target='data', update_mode='extend', inplace=True, delete_sources=True)
            Transformer.map(data, target='sub_systems[n].tmp', action='delete', inplace=True)
        """
        transformer = cls(
            mapping_dict=rules or rule,
            source=source,
            target=target,
            default_value=default_value,
            conditions=conditions,
            use_rule=use_rule,
            update_mode=update_mode,
            action=action,
        )
        return transformer.transform(
            data,
            target_data=target_data,
            inplace=inplace,
            delete_sources=delete_sources,
            update_mode=update_mode,
        )

    @staticmethod
    def has_array_notation(rule: Rule) -> bool:
        """
        Checks whether a rule uses array index placeholders in target or source.
        """
        if rule.target:
            _, target_indices = Transformer.get_path_sections(
                rule.target, is_target=True
            )
            if target_indices:
                return True
        if rule.source:
            _, source_indices = Transformer.get_path_sections(rule.source)
            if source_indices:
                return True
        return False

    @staticmethod
    def parse_path(path: str) -> list[str | int]:
        """
        Parses a JMESPath-like path into a list of keys and indices.

        Args:
            path (str): The path string to parse.

        Returns:
            list[Union[str, int]]: A list containing string keys and integer indices.
        """
        if not path:
            return []
        pattern = re.compile(r'([^\[\].]+)|\[(\d+)\]')
        parts = []
        for match in pattern.finditer(path):
            key, index = match.groups()
            if key is not None:
                parts.append(key)
            elif index is not None:
                parts.append(int(index))
        return parts

    @staticmethod
    def apply_condition(
        condition: Condition,
        source: dict[str, Any],
        default_path: str | None = None,
    ) -> bool:
        path = (
            condition.regex_condition.regex_path
            or default_path
            or condition.regex_condition.regex_pattern
        )
        value = jmespath.search(path, source)
        if value is None:
            return False
        value_str = str(value)
        return bool(re.match(condition.regex_condition.regex_pattern, value_str))

    @staticmethod
    def update_value(
        existing: Any, value: Any, update_mode: UpdateMode | None = None
    ) -> Any:
        """
        Combines an existing target value with a new value according to `update_mode`
        and returns the result. Dicts are updated in place.

        Args:
            existing (Any): The value currently at the target, None if there is none.
            value (Any): The new value.
            update_mode (str, optional): 'replace' (default) returns `value`.
                'overwrite' recursively merges dicts, `value` wins on conflicts.
                'extend' recursively merges dicts, `existing` wins on conflicts, and
                lists are appended.
        """
        if update_mode in (None, 'replace') or existing is None:
            return value
        if isinstance(existing, dict) and isinstance(value, dict):
            for key, new in value.items():
                existing[key] = Transformer.update_value(
                    existing.get(key), new, update_mode
                )
            return existing
        if update_mode == 'extend':
            if isinstance(existing, list) and isinstance(value, list):
                existing.extend(value)
            return existing
        return value

    @staticmethod
    def _set_root_value(
        value: Any, data: Any, update_mode: UpdateMode | None = None
    ) -> None:
        """
        Sets a value at the root (empty target path). The root object is updated in
        place, so it has to be of the same container type as the value.
        """
        if isinstance(data, dict) and isinstance(value, dict):
            if update_mode in (None, 'replace'):
                value = dict(value)
                data.clear()
                data.update(value)
            else:
                Transformer.update_value(data, value, update_mode)
        elif isinstance(data, list) and isinstance(value, list):
            if update_mode == 'extend':
                data.extend(value)
            else:
                data[:] = value
        else:
            raise TypeError(
                f'Cannot set a {type(value).__name__} at the root of a '
                f'{type(data).__name__}'
            )

    @staticmethod
    def set_value(
        path: str, value: Any, data: Any, update_mode: UpdateMode | None = None
    ) -> None:
        """
        Sets a value in a nested dictionary or list based on the provided path.

        Args:
            path (str): The JMESPath-like path indicating where to set the value.
            value (Any): The value to set.
            data (Any): The target data structure (dict or list).
            update_mode (str, optional): How to combine `value` with an existing value
                at `path`, see `update_value`. Defaults to 'replace'.

        Raises:
            TypeError: If there's a mismatch between expected and actual data types.
            ValueError: If the path contains a wildcard key.
            IndexError: If a list index is out of bounds.
        """
        parts = Transformer.parse_path(path)
        if '*' in parts:
            raise ValueError(
                f"Wildcard key in target path '{path}' is not supported. To move all "
                'keys of a section into an existing section, target the section '
                "itself and set `update_mode` to 'overwrite' or 'extend'."
            )
        # the target must not share references with the source data or the rules,
        # otherwise modifying one would also modify the other
        value = deepcopy(value)
        if not parts:
            Transformer._set_root_value(value, data, update_mode)
            return
        current = data

        for i, part in enumerate(parts):
            if i == len(parts) - 1:
                if isinstance(part, int):
                    if not isinstance(current, list):
                        raise TypeError(
                            f"Expected list at path '{'.'.join(map(str, parts[:i]))}', "
                            f'but got {type(current).__name__}'
                        )
                    while len(current) <= part:
                        current.append(None)
                    current[part] = Transformer.update_value(
                        current[part], value, update_mode
                    )
                else:
                    if not isinstance(current, dict):
                        raise TypeError(
                            f"Expected dict at path '{'.'.join(map(str, parts[:i]))}', "
                            f'but got {type(current).__name__}'
                        )
                    current[part] = Transformer.update_value(
                        current.get(part), value, update_mode
                    )
            else:
                next_part = parts[i + 1]
                if isinstance(part, int):
                    if not isinstance(current, list):
                        raise TypeError(
                            f"Expected list at path '{'.'.join(map(str, parts[:i]))}', "
                            f'but got {type(current).__name__}'
                        )
                    while len(current) <= part:
                        current.append({})
                    if current[part] is None:
                        current[part] = [] if isinstance(next_part, int) else {}
                    current = current[part]
                else:
                    if not isinstance(current, dict):
                        raise TypeError(
                            f"Expected dict at path '{'.'.join(map(str, parts[:i]))}', "
                            f'but got {type(current).__name__}'
                        )
                    if part not in current or current[part] is None:
                        current[part] = [] if isinstance(next_part, int) else {}
                    elif isinstance(next_part, int) and not isinstance(
                        current[part], list
                    ):
                        raise TypeError(
                            f"Expected list at path '{'.'.join(map(str, parts[: i + 1]))}', "
                            f'but got {type(current[part]).__name__}'
                        )
                    elif isinstance(next_part, str) and not isinstance(
                        current[part], dict
                    ):
                        raise TypeError(
                            f"Expected dict at path '{'.'.join(map(str, parts[: i + 1]))}', "
                            f'but got {type(current[part]).__name__}'
                        )
                    current = current[part]

    @staticmethod
    def get_array_regex(path, prefix_only=False):
        """
        Converts a path with array indexes given as [*]/[n] to a regex pattern that matches and captures paths with any index.
        """
        re_pattern = re.escape(path)
        suffix = r'(?:[\.\[].*)?$' if prefix_only else '$'
        re_pattern = (
            '^' + re.sub(r'\\\[((n|\\\*)\d*?)\\\]', r'\[(\\d+)\]', re_pattern) + suffix
        )
        return re.compile(re_pattern)

    @staticmethod
    def get_all_paths(data, current_path=''):
        paths = [current_path] if current_path else []
        if isinstance(data, dict):
            for k, v in data.items():
                new_path = f'{current_path}.{k}' if current_path else k
                paths.extend(Transformer.get_all_paths(v, new_path))
        elif isinstance(data, list):
            for i, v in enumerate(data):
                new_path = f'{current_path}[{i}]'
                paths.extend(Transformer.get_all_paths(v, new_path))
        return paths

    @staticmethod
    def get_new_path(match, path, sections):
        """
        Constructs a new path by replacing the array index placeholders with actual index values from the matched path.
        """
        new_path = ''
        start = 0
        for ngroup, group in enumerate(match.groups()):
            new_path += path[start : sections[ngroup].span()[0]] + f'[{group}]'
            start = sections[ngroup].span()[1]
        new_path += path[start:]
        return new_path

    @staticmethod
    def get_array_match_path(path, sections):
        sections_to_remove = [
            i.group() for i in sections if i.group('filter') or i.group('multi_select')
        ]
        for i in sections_to_remove:
            path = path.replace(i, '')
        return path

    @staticmethod
    def get_path_sections(path, is_target: bool = False):
        if not path:
            return [], []
        pattern_str = (
            (
                r'(?P<index>\[(?:n\d*|\*)\])|'
                r'(?P<filter>\[(?:\?.*?\]|\]))|'
                r'(?P<multi_select>\.?(?:\[(?!\?)[^\]]*\]|\{[^\}]*\}))'
            )
            if is_target
            else (
                r'(?P<index>\[(?:n\d*)\])|'
                r'(?P<filter>\[(?:\*\]|\?.*?\]|\]))|'
                r'(?P<multi_select>\.?(?:\[(?!\?)[^\]]*\]|\{[^\}]*\}))'
            )
        )
        capture_pattern = re.compile(pattern_str)
        sections = [x for x in capture_pattern.finditer(path)]
        index_sections = [i for i in sections if i.group('index')]
        return sections, index_sections

    @staticmethod
    def _resolve_array_rule(data_paths, rule, name):
        """
        Resolves a single rule with array indexes of type [n<number>] and generates new rules for all matching paths in the source data.
        """
        c = 0
        resolved_rules = {}

        source_path = rule.source
        target_path = rule.target

        source_sections, source_index_sections = Transformer.get_path_sections(
            source_path
        )

        target_sections, target_index_sections = Transformer.get_path_sections(
            target_path, is_target=True
        )
        if not source_index_sections and not target_index_sections:
            return {name: Rules(name=name, rules={name: rule})}
        if source_path is not None:
            if len(source_index_sections) != len(target_index_sections):
                raise ValueError(
                    'Different number of array index placeholders between source and target'
                )
            if [i.group() for i in source_index_sections] != [
                i.group() for i in target_index_sections
            ]:
                raise ValueError(
                    'Mismatch between source and target array index placeholders'
                )

        if source_path is not None and source_index_sections:
            match_path = source_path
            match_sections = source_sections
            match_index_sections = source_index_sections
        else:
            match_path = target_path
            match_sections = target_sections
            match_index_sections = target_index_sections

        last_index_span_end = match_index_sections[-1].span()[1]
        prefix_path = match_path[:last_index_span_end]

        array_match_path = Transformer.get_array_match_path(prefix_path, match_sections)
        re_pattern = Transformer.get_array_regex(array_match_path, prefix_only=True)

        seen_indices = set()
        for i in data_paths:
            match = re_pattern.match(i)
            if match:
                groups = match.groups()
                if groups in seen_indices:
                    continue
                seen_indices.add(groups)

                if source_path is not None:
                    new_source_path = Transformer.get_new_path(
                        match, source_path, source_index_sections
                    )
                else:
                    new_source_path = None

                new_target_path = Transformer.get_new_path(
                    match, target_path, target_index_sections
                )

                new_conditions = None
                if rule.conditions:
                    placeholder_map = {
                        sec.group(): val
                        for sec, val in zip(match_index_sections, groups)
                    }
                    new_conditions = []
                    for cond in rule.conditions:
                        cond_copy = cond.copy(deep=True)
                        regex_path = cond_copy.regex_condition.regex_path
                        if regex_path:
                            _, cond_index_sections = Transformer.get_path_sections(
                                regex_path
                            )
                            if cond_index_sections:
                                new_regex_path = ''
                                start = 0
                                for sec in cond_index_sections:
                                    ph = sec.group()
                                    idx_val = placeholder_map.get(ph)
                                    if (
                                        idx_val is None
                                        and len(match_index_sections) == 1
                                    ):
                                        idx_val = groups[0]
                                    if idx_val is not None:
                                        new_regex_path += (
                                            regex_path[start : sec.span()[0]]
                                            + f'[{idx_val}]'
                                        )
                                        start = sec.span()[1]
                                new_regex_path += regex_path[start:]
                                cond_copy.regex_condition.regex_path = new_regex_path
                        new_conditions.append(cond_copy)

                resolved_rules[f'{name}_resolved_{c}'] = Rule(
                    source=new_source_path,
                    target=new_target_path,
                    conditions=new_conditions,
                    default_value=rule.default_value,
                    use_rule=rule.use_rule,
                    update_mode=rule.update_mode,
                )
                c += 1
        return {
            name: Rules(
                name=name,
                rules=resolved_rules,
            )
        }

    @staticmethod
    def resolve_array_rules(data_paths, rules, mapping_name=''):
        """
        Resolves rules with array indexes of type [n<number>] to apply the transformations to all matching paths in the source data.
        """
        resolved_rules = {}
        if isinstance(rules, dict):
            for rule_name, rule in rules.items():
                resolved_rules.update(
                    Transformer.resolve_array_rules(data_paths, rule, rule_name)
                )
        elif isinstance(rules, Rules):
            for rule_name, rule in rules.rules.items():
                resolved_rules.update(
                    Transformer._resolve_array_rule(data_paths, rule, rule_name)
                )
        elif isinstance(rules, Rule):
            return Transformer._resolve_array_rule(data_paths, rules, '')

        if mapping_name:
            r_rules = {
                k: v for n, r in resolved_rules.items() for k, v in r.rules.items()
            }
            resolved_rules = {
                mapping_name: Rules(
                    name=getattr(rules, 'name', rule_name), rules=r_rules
                )
            }

        return resolved_rules

    @staticmethod
    def _delete_concrete_path(data: Any, path: str) -> bool:
        """
        Deletes a single path without placeholders. Returns False if the path does
        not exist.
        """
        parts = Transformer.parse_path(path)
        if not parts:
            return False
        current = data
        try:
            for part in parts[:-1]:
                current = current[part]
            del current[parts[-1]]
        except (KeyError, IndexError, TypeError):
            return False
        return True

    @staticmethod
    def _delete_concrete_paths(data: Any, paths: list[str]) -> None:
        """
        Deletes paths without placeholders. Paths are deleted from the deepest and
        highest list index first, so that earlier deletions do not shift the indices
        of later ones.
        """

        def sort_key(path):
            return [(isinstance(p, int), p) for p in Transformer.parse_path(path)]

        for path in sorted(set(paths), key=sort_key, reverse=True):
            Transformer._delete_concrete_path(data, path)

    @staticmethod
    def resolve_target_paths(data: Any, path: str) -> list[str]:
        """
        Resolves the array placeholders (`[n]`, `[n1]`, `[*]`, ...) in a target path
        to the concrete paths that exist in the data.
        """
        _, index_sections = Transformer.get_path_sections(path, is_target=True)
        if not index_sections:
            return [path]
        resolved = Transformer._resolve_array_rule(
            Transformer.get_all_paths(data), Rule(target=path), 'resolved'
        )
        return [rule.target for rule in resolved['resolved'].rules.values()]

    @staticmethod
    def delete_path(data: Any, path: str) -> Any:
        """
        Deletes a path from the data in place. Array placeholders (`[n]`, `[n1]`,
        `[*]`, ...) delete the path in every matching list element. Paths that do
        not exist are ignored.

        Returns:
            Any: The data, to allow chaining.
        """
        if path:
            Transformer._delete_concrete_paths(
                data, Transformer.resolve_target_paths(data, path)
            )
        return data

    @staticmethod
    def delete_moved_sources(data, moves: list[tuple[str, str]]):
        """
        Deletes the concrete source paths that were transferred to a target.

        Sources are skipped if a target was written at or below them, since deleting
        them would also delete the transferred data.
        """
        target_parts = [Transformer.parse_path(t) for _, t in moves]
        sources = []
        for source, _ in moves:
            parts = Transformer.parse_path(source)
            if not parts:
                continue
            if any(t[: len(parts)] == parts for t in target_parts):
                continue
            sources.append(source)
        Transformer._delete_concrete_paths(data, sources)
        return data

    def resolve_reference(
        self, rule: Rule, all_rules: dict[str, Rules], visited=None
    ) -> Rule:
        """
        Resolves a rule reference specified in the `use_rule` field.

        Args:
            rule (Rule): The current rule that may reference another rule.
            all_rules (dict[str, Rules]): All available rule sets.
            visited (set, optional): Set of visited references to detect circular dependencies.

        Returns:
            Rule: The resolved rule with overridden fields if a reference exists.
        """
        if visited is None:
            visited = set()

        if rule.use_rule and rule.use_rule.startswith('#'):
            if rule.use_rule in visited:
                raise ValueError(
                    f"Circular reference detected for use_rule '{rule.use_rule}'."
                )
            visited.add(rule.use_rule)

            ref_path = rule.use_rule[1:]
            try:
                mapping_name, rule_name = ref_path.split('.', 1)
            except ValueError:
                raise ValueError(
                    f"Invalid use_rule format: '{rule.use_rule}'. Expected format '#mapping.rule_name'."
                )

            if mapping_name not in all_rules:
                raise ValueError(
                    f"Mapping name '{mapping_name}' not found in the mapping dictionary."
                )

            referenced_rules = all_rules[mapping_name].rules
            if rule_name not in referenced_rules:
                raise ValueError(
                    f"Rule name '{rule_name}' not found in mapping '{mapping_name}'."
                )

            referenced_rule = referenced_rules[rule_name]
            rule = rule.override_fields(referenced_rule)
            rule.use_rule = referenced_rule.use_rule

            rule = self.resolve_reference(rule, all_rules, visited)

        return rule

    def transform_dict(
        self,
        rule: Rule,
        source: dict[str, Any],
        target: Any,
        all_rules: dict[str, Rules],
        parent_source_path: str = '',
        parent_target_path: str = '',
        visited=None,
        array_rules: bool = False,
        moves: list[tuple[str, str]] | None = None,
        default_update_mode: UpdateMode | None = None,
    ) -> Any:
        """
        Transforms the source dictionary into the target based on the provided rule.

        Args:
            rule (Rule): The transformation rule to apply.
            source (dict[str, Any]): The source data.
            target (Any): The target data structure.
            all_rules (dict[str, 'Rules']): All available rule sets.
            parent_source_path (str, optional): The parent source path.
            parent_target_path (str, optional): The parent target path.
            visited (set, optional): Set of visited references to detect circular dependencies.
            moves (list, optional): If given, the concrete (source, target) paths of
                values transferred from the source are appended to it.
            default_update_mode (str, optional): The update mode to use if the rule
                does not define one.

        Returns:
            Any: The updated target data structure.
        """
        resolved_rule = self.resolve_reference(rule, all_rules, visited)
        if resolved_rule.action == 'delete':
            return self.delete_path(target, resolved_rule.target or parent_target_path)
        is_array_rule = array_rules or Transformer.has_array_notation(resolved_rule)
        if is_array_rule:
            source_data_paths = Transformer.get_all_paths(source)
            target_data_paths = Transformer.get_all_paths(target) if target else []
            data_paths = list(dict.fromkeys(source_data_paths + target_data_paths))
            resolved_array_rules = self._resolve_array_rule(
                data_paths, resolved_rule, 'resolved_array_rule'
            )
            for rule_name, array_rule in resolved_array_rules[
                'resolved_array_rule'
            ].rules.items():
                target = self.transform_dict(
                    array_rule,
                    source,
                    target,
                    all_rules,
                    parent_source_path,
                    parent_target_path,
                    visited,
                    array_rules=False,
                    moves=moves,
                    default_update_mode=default_update_mode,
                )
            return target

        current_source_path = resolved_rule.source or parent_source_path
        current_target_path = resolved_rule.target or parent_target_path

        conditions_met = True
        if resolved_rule.conditions:
            conditions_met = all(
                self.apply_condition(cond, source, current_source_path)
                for cond in resolved_rule.conditions
            )

        source_value = None
        if current_source_path:
            source_value = jmespath.search(current_source_path, source)

        update_mode = resolved_rule.update_mode or default_update_mode
        if conditions_met:
            if source_value is not None:
                self.set_value(current_target_path, source_value, target, update_mode)
                if moves is not None:
                    moves.append((current_source_path, current_target_path))
            elif resolved_rule.default_value is not None:
                self.set_value(
                    current_target_path,
                    resolved_rule.default_value,
                    target,
                    update_mode,
                )
        else:
            if (
                current_source_path is not None
                and resolved_rule.default_value is not None
            ):
                if any(
                    (cond.regex_condition.regex_path or current_source_path)
                    == current_source_path
                    for cond in resolved_rule.conditions
                ):
                    self.set_value(
                        current_target_path,
                        resolved_rule.default_value,
                        target,
                        update_mode,
                    )

        return target

    def dict_to_dict(
        self,
        source: dict[str, Any],
        rules: Rules,
        target: Any = None,
        array_rules: bool = False,
        moves: list[tuple[str, str]] | None = None,
        update_mode: UpdateMode | None = None,
        delete_sources: bool = False,
    ) -> Any:
        """
        Applies all rules in a Rules object to transform the source dictionary into the target.

        Args:
            source (dict[str, Any]): The source data.
            rules (Rules): The set of rules to apply.
            target (Optional[Any], optional): The initial target data structure. Defaults to None.
            moves (list, optional): Collects the concrete (source, target) paths of
                transferred values.
            update_mode (str, optional): The update mode for rules that define neither
                their own nor inherit one from `rules.update_mode`.
            delete_sources (bool, optional): Whether to delete the transferred source
                paths from the target. For sequential rule sets, the sources of a rule
                are deleted right after it is applied, otherwise after all rules.

        Returns:
            Any: The transformed target data structure.
        """
        if target is None:
            target = {} if isinstance(source, dict) else []
        default_update_mode = rules.update_mode or update_mode
        all_moves: list[tuple[str, str]] = []
        for rule_name, rule in rules.rules.items():
            rule_moves: list[tuple[str, str]] = []
            self.transform_dict(
                rule,
                target if rules.sequential else source,
                target,
                self.mapping_dict,
                array_rules=array_rules,
                moves=rule_moves,
                default_update_mode=default_update_mode,
            )
            if rules.sequential and delete_sources:
                self.delete_moved_sources(target, rule_moves)
            all_moves.extend(rule_moves)
        if delete_sources and not rules.sequential:
            self.delete_moved_sources(target, all_moves)
        if moves is not None:
            moves.extend(all_moves)
        return target

    def transform(
        self,
        source_data: dict[str, Any],
        mapping_name: str | None = None,
        target_data: Any = None,
        inplace: bool = False,
        array_rules: bool = False,
        delete_sources: bool = False,
        *,
        source: str | None = None,
        target: str | None = None,
        default_value: Any = None,
        conditions: list[Condition] | None = None,
        rule: Rule | dict[str, Any] | None = None,
        update_mode: UpdateMode | None = None,
        action: RuleAction | None = None,
    ) -> Any:
        """
        Transforms the source data into the target data based on the specified mapping.

        Args:
            source_data (dict[str, Any]): The source JSON data.
            mapping_name (str): The name of the mapping to use. Default is None.
            target_data (Optional[Any], optional): The initial target data structure. Defaults to None.
            inplace (bool, optional): Whether to perform the transformation in place. Defaults to False.
            array_rules (bool, optional): Whether to resolve array rules. Defaults to False.
            delete_sources (bool, optional): Whether to delete the source paths that were
                transferred to a target. Array placeholders are resolved to the concrete
                paths. Sources containing their target are kept. Defaults to False.
            source (str, optional): Optional source path for direct single-rule transformation.
            target (str, optional): Optional target path for direct single-rule transformation.
            default_value (Any, optional): Optional default value for direct single-rule transformation.
            conditions (list[Condition], optional): Optional conditions for direct single-rule transformation.
            rule (Rule or dict, optional): Optional rule for direct single-rule transformation.
            update_mode (str, optional): Update mode for a direct single-rule
                transformation, otherwise the default for all rules that define
                neither their own nor inherit one from the rule set.
            action (str, optional): Optional action for direct single-rule transformation.

        Raises:
            ValueError: If the specified mapping name does not exist.

        Returns:
            Any: The transformed target data structure.
        """
        if inplace:
            target_data = deepcopy(source_data)

        if target is not None:
            single_rule = Rule(
                source=source,
                target=target,
                default_value=default_value,
                conditions=conditions,
                update_mode=update_mode,
                action=action,
            )
            mapping = Rules(name='default', rules={'rule': single_rule})
        elif rule is not None:
            single_rule = rule if isinstance(rule, Rule) else Rule(**rule)
            mapping = Rules(name='default', rules={'rule': single_rule})
        else:
            if not mapping_name:
                if len(self.mapping_dict) == 1:
                    mapping_name = list(self.mapping_dict.keys())[0]
                elif 'default' in self.mapping_dict:
                    mapping_name = 'default'
                elif isinstance(source_data, dict) and source_data:
                    first_key = list(source_data.keys())[0]
                    if first_key in self.mapping_dict:
                        mapping_name = first_key
                    elif self.mapping_dict:
                        mapping_name = list(self.mapping_dict.keys())[0]

            if not mapping_name or mapping_name not in self.mapping_dict:
                raise ValueError(
                    f"Mapping name '{mapping_name}' not found in the transformation dictionary"
                )
            mapping = self.mapping_dict[mapping_name]

        if mapping.sequential and not inplace:
            if target_data is not None:
                raise ValueError(
                    'Sequential rule sets transform a copy of the source data step by '
                    'step, `target_data` is not supported.'
                )
            target_data = deepcopy(source_data)

        try:
            if target_data is None and any(
                rule.target.startswith('[') for rule in mapping.rules.values()
            ):
                target_data = []
            return self.dict_to_dict(
                source_data,
                mapping,
                target_data,
                array_rules=array_rules,
                update_mode=update_mode,
                delete_sources=delete_sources,
            )
        except Exception as e:
            raise e
