import json
import itertools
from pprint import pprint
from collections import defaultdict

def find_rules_for_variable(rules, variable):
    """
    Recursively search for rules that reference a specific JSONLogic variable.
    Returns a list of matching rule objects.
    """
    matches = []

    def search(obj):
        if isinstance(obj, dict):
            # If object contains "var": variable, record top-level rule
            if "var" in obj and obj["var"] == variable:
                matches.append(current_rule)
            for v in obj.values():
                search(v)
        elif isinstance(obj, list):
            for v in obj:
                search(v)

    for rule in rules:
        current_rule = rule
        search(rule)

    return matches

def extract_variables(rules):
    """
    Recursively extract all unique variable names from a list or dict
    of JSONLogic rules.
    """
    variables = set()

    def walk(node):
        if isinstance(node, dict):
            # If this node defines a variable, collect it
            if "var" in node:
                variables.add(node["var"])
            # Otherwise recurse into all values
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    walk(rules)
    return sorted(variables)


def generate_data_combinations(variables, features_map):
    """
    Generate all combinations of measurements for the given variables.
    Returns dictionaries with keys:
    - data: {var: value}
    - labels: {var: label}
    """
    # Build lists of (label, value) pairs for each variable
    value_lists = []
    for var in variables:
        measurements = features_map.get(var, {})
        pairs = [(label, value) for label, value in measurements.items()]
        value_lists.append(pairs)

    # Cartesian product across all variables
    for combo in itertools.product(*value_lists):
        # combo is like: (("GFA of Unit (m2)", 35), ("FA1", 1.5), ("Vol1", 3.7), ("Units1", 3))
        data_context = {}
        label_context = {}
        for var, (label, value) in zip(variables, combo):
            data_context[var] = value
            label_context[var] = label

        yield {
            "data": data_context,
            "labels": label_context
        }

def eval_rule(rule, data):
    """
    Recursively evaluate a JSONLogic-like rule using pure Python.
    Supports: <, >, <=, >=, ==, !=, and, or, if, var.
    `data` must be a dict mapping variable names to values.
    """

    if isinstance(rule, dict):
        for op, args in rule.items():
            if op == "var":
                # handle variable lookups: {"var": "clear_height"} or {"var": ["clear_height"]}
                key = args if isinstance(args, str) else args[0]
                return data.get(key)

            elif op in ("<", ">", "<=", ">=", "==", "!="):
                left = eval_rule(args[0], data)
                right = eval_rule(args[1], data)

                if left is None or right is None:
                    return False  # missing data -> fail safe

                if op == "<":
                    return left < right
                elif op == ">":
                    return left > right
                elif op == "<=":
                    return left <= right
                elif op == ">=":
                    return left >= right
                elif op == "==":
                    return left == right
                elif op == "!=":
                    return left != right

            elif op == "and":
                return all(eval_rule(arg, data) for arg in args)
            elif op == "or":
                return any(eval_rule(arg, data) for arg in args)

            elif op == "if":
                condition = eval_rule(args[0], data)
                if condition:
                    return eval_rule(args[1], data)
                else:
                    return eval_rule(args[2], data)

            else:
                raise ValueError(f"Unsupported operator: {op}")

    elif isinstance(rule, list):
        # list of rules (used inside "and"/"or")
        return [eval_rule(r, data) for r in rule]

    else:
        # literal (number, bool, string)
        return rule


# --- Load JSONLogic rules ---
def check_compliance(jsonrules_path,features_map):
    with open(jsonrules_path, "r") as f:
        rules = json.load(f)

    results =[]
    for rule in rules:
        results.append(rule)
        variables_needed = extract_variables(rule)
        print("rule = ", rule)
        print(f"Variables needed for this rule: {variables_needed}")
        if len(variables_needed) == 0:
            results.append({"rule": rule, "result": "❌ No variables found"})
            continue
        elif len(variables_needed) > 1:
            missing_vars = [var for var in variables_needed if not features_map.get(var) or (isinstance(features_map.get(var), (list, tuple)) and len(features_map[var]) == 0)]
            if missing_vars:
                results.append({
                    "rule": rule,
                    "missing_vars": missing_vars,
                    "result": "❌ Skipped (no data)"
                })
                continue
            rule_results = []
            for combo in generate_data_combinations(variables_needed, features_map):
                data = combo["data"]
                if any(v is None for v in data.values()):
                    continue
                labels = combo["labels"]
                result = eval_rule(rule, data)
                rule_results.append(result)

                results.append({
                    "labels": labels,
                    "values": data,
                    "result": result
                })

            if not rule_results:
                results.append({
                    "rule": rule,
                    "result": "❌ Skipped (no data)"
                })
        else:
            var = variables_needed[0]
            measurements = features_map.get(var, {})

            # ✅ Guard: Skip if no measurements at all
            if not measurements:
                results.append({
                    "rule": rule,
                    "missing_vars": [var],
                    "result": "❌ Skipped (no data)"
                })
                continue
            rule_results = []
            for feature, measurement in measurements.items():
                if measurement is None:
                    continue
                print("feature=",feature)
                print("measurement=",measurement)
                data = {variables_needed[0]:measurement}
                print("data=",data)
                result = eval_rule(rule, data)
                rule_results.append(result)
                
                results.append({
                    "rule": rule,
                    "labels": feature,
                    "values": data,
                    "result": result
                })

            if not rule_results:
                results.append({
                    "rule": rule,
                    "result": "❌ Skipped (no data)"
                })

    grouped_results = defaultdict(list)
    current_rule = None
    for entry in results:
        if isinstance(entry, dict) and "result" in entry:
            grouped_results[current_rule].append(entry)
        else:
            current_rule = str(entry)
            grouped_results[current_rule] = []

    return grouped_results
