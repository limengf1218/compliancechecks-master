import json
import os

def extract_json_vars_primative(obj, vars_set=None):
    if vars_set is None:
        vars_set = set()
    if isinstance(obj, dict):
        for key, value in obj.items():
            if key == "var":
                vars_set.add(value)
            else:
                extract_json_vars_primative(value, vars_set)
    elif isinstance(obj, list):
        for item in obj:
            extract_json_vars_primative(item, vars_set)
    
    return sorted(vars_set)

def extract_json_vars(json_path):
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    variables = extract_json_vars_primative(data)
    return variables

if __name__ == "__main__":
    
    base_dir = os.path.dirname(os.path.abspath(__file__))
    json_path = os.path.join(base_dir, 'Sample Inputs','JSON' ,'HS JsonRules.json')

    print("Extracted variable names:", extract_json_vars(json_path))