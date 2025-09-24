import os
import ollama
import json
import re

def extract_features_to_find_text(json_logic_variables, dxf_texts):
  """
  Match json_logic_variables to relevant DXF text labels and return a flat feature_to_var mapping.
  Ensures output is a valid JSON dictionary with no nesting.
  """
  dxf_texts = dxf_texts

  json_var_str = json.dumps(json_logic_variables)
  dxf_text_str = ','.join(dxf_texts)
  print("json_var joined=",json_var_str)
  print("dxf_dimensions joined=",dxf_text_str)

  prompt = f"""
You are an expert in construction DXF drawing interpretation and compliance checking.

You are given:
- A list of DXF text labels extracted from a CAD drawing: {dxf_text_str}
- A list of compliance feature variables that must be checked: {json_var_str}

Your task:
1. For each compliance feature variable, find all DXF text labels from the provided list that represent that feature.
2. Only use exact strings from the provided DXF text list — do not create or rephrase labels.
3. Include all relevant matches for each feature variable.
4. If no matching DXF text exists for a feature variable, return an empty array for that feature.

Important rules:
- Output must be a **single valid JSON object**.
- Keys must be exactly the feature variables from the provided list where its capitalization are kept.
- Values must be arrays of **exact DXF text labels** taken from the provided DXF list.
- Do not output code, markdown, or explanations — only the JSON object.

Output requirements:
- The output must work with any given set of variables and DXF text labels.
- Do not hardcode example keys or example DXF text — always use the actual provided lists.
"""

  response = ollama.chat(
      model="llama3.1",
      options={"temperature": 0},
      messages=[
          {
              "role": "system",
              "content": "You are a strict JSON generator. Always return valid JSON, never explanations or nested objects."
          },
          {"role": "user", "content": prompt},
      ]
  )

  raw_output = response.message.content.strip()
  if raw_output.startswith("```"):
      raw_output = re.sub(r"^```[a-zA-Z]*\n?", "", raw_output)
      raw_output = raw_output.rstrip("`").strip()

  try:
      workable_jsonoutput = json.loads(raw_output)
  except Exception as e:
      print("❌ JSON decode error:", e)
      print("raw_output was:", repr(raw_output))
      workable_jsonoutput = {}

  dxf_features = []
  print("workable_jsonoutput",workable_jsonoutput)
  print("raw_output",raw_output)

  for _ in workable_jsonoutput:
      dxf_features.extend(workable_jsonoutput[_])

  print("dxf_features",dxf_features)
  return workable_jsonoutput, dxf_features

if __name__ == "__main__":
  from Extract_Text_from_DXF import extract_text_from_dxf
  from Extract_JsonLogic_Variables import extract_json_vars

  base_dir = os.path.dirname(os.path.abspath(__file__))
  dxf_path = os.path.join(base_dir, 'Sample Inputs','DXF' ,'HS-53SA-05-no-hatch.dxf')
  json_path = os.path.join(base_dir, 'Sample Inputs','JSON' ,'HS JsonRules.json')

  dxf_texts, dxf_entity_informations = extract_text_from_dxf(dxf_path)
  json_variables = extract_json_vars(json_path)
  print("json_var=",json_variables)
  print("dxf_texts=",dxf_texts)

  #json_variables = ['clear_height must not be less than 1500', 'gfa of housing shelter', 'hs_ceiling_slab_thickness must be more than 300', 'hs_floor_area of housing shelter', 'hs_square_units of housing shelter', 'hs_unobstructed_distance must be more than 700', 'hs_volume of housing shelter']

  json_map,dxf_features = extract_features_to_find_text(json_variables, dxf_texts)

  print("\n🔎 Features to Find:\n", json_map)