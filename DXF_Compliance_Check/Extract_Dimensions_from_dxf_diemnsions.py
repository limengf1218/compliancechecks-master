import os 
import ezdxf 
import re 
import json
  
def clean_dxf_text(text: str) -> str:
    """
    Cleans DXF text by removing MTEXT formatting codes, braces, brackets, and placeholders.
    Example:
    '{<>\\P[HS Min Ceiling Ht]}' -> 'HS Min Ceiling Ht'
    '[HS Clear Depth]' -> 'HS Clear Depth'
    '(HS Clear Width)' -> 'HS Clear Width'
    """
    if not text:
        return ""

    # Remove grouping braces { }
    text = text.strip("{}")

    # Remove <> placeholders
    text = text.replace("<>", "")

    # Replace \P (paragraphs) with space
    text = text.replace("\\P", " ")

    # Remove any \X, \C7, \H, \F style MTEXT formatting codes
    text = re.sub(r'\\[A-Za-z0-9]+', '', text)

    # Remove leading/trailing brackets or parentheses
    text = re.sub(r'^[\[\(\s]+', '', text)
    text = re.sub(r'[\]\)\s]+$', '', text)

    # Collapse multiple spaces into one
    text = re.sub(r'\s+', ' ', text)

    return text.strip()

def extract_number_from_text(text): 
    match = re.search(r"(\d+(?:\.\d+)?)", text) 
    return float(match.group(1)) if match else None 

def extract_measurements(dxf_path, FEATURES,debug=False): 
    doc = ezdxf.readfile(dxf_path) 
    msp = doc.modelspace()
    results = {feature: None for feature in FEATURES} 
    best_match_scores = {feature: 0 for feature in FEATURES} 
    for e in msp: 
        try: 
            if e.dxftype() == "DIMENSION": 
                cleaned_text = clean_dxf_text(e.dxf.text)
                if cleaned_text in FEATURES:
                    try: 
                        measurement = e.get_measurement() 
                        print("measurement=",measurement)
                        results[cleaned_text] = measurement
                    except AttributeError: 
                        pass 
        except Exception: 
            continue 
    return results 

if __name__ == "__main__": 
    base_dir = os.path.dirname(os.path.abspath(__file__)) 
    dxf_file = os.path.join(base_dir, "Sample Inputs", "DXF", "HS-53SA-05-no-hatch.dxf") 
    FEATURES = ["HS Min Ceiling Ht", "HS Clear ceiling Ht", "HS Floor Area of Housing Shelter",  "HS Floor Area of Housing Shelter", "HS Square Units of Housing Shelter", "HS Clear Width", "HS Clear Depth"]
  
    feature_measurements = extract_measurements(dxf_file, FEATURES) 
    
    print("feature_measurements",feature_measurements)
    to_pop = []
    for _ in feature_measurements:
        print("response[_]=",feature_measurements[_])
        if feature_measurements[_] == None:
            to_pop.append(_)
    for _ in to_pop:
        feature_measurements.pop(_)
    print("feature_measurements",feature_measurements)

    with open("hs_feature_measurements.json", "w") as f: 
        json.dump(feature_measurements, f, indent=4) 
        print(json.dumps(feature_measurements, indent=4)) 
        print("\n✅ Saved results to hs_feature_measurements.json")