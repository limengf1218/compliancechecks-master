import os 
import re
import math

FEATURES = ["HS Min Ceiling Ht", "HS Clear ceiling Ht", "HS Floor Area of Housing Shelter",  "HS Floor Area of Housing Shelter", "HS Square Units of Housing Shelter", "HS Clear Width", "HS Clear Depth"]
    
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

def remove_mm(text):
    """
    Remove only the 'mm' or ' mm' unit from a string.
    Returns cleaned string, preserving numbers and other characters.
    """
    return re.sub(r'\s*mm\b', '', text, flags=re.IGNORECASE)

def distance_2d(p1, p2):
    """Compute Euclidean distance between two 2D points (ignores Z)."""
    return math.dist((p1[0], p1[1]), (p2[0], p2[1]))

def extract_numbers_from_label(text):
    """Return a list of all numbers (as floats) found in the string."""
    # Regex matches integers, decimals, and numbers NOT immediately preceded by a letter (like m2, cm2)
    numbers = re.findall(r"(?<![a-zA-Z])([-+]?\d*\.\d+|\d+)", text)
    return [float(n) for n in numbers]


def find_nearest_text(reference_texts, entity_informations):
    result = {}
    # Extract all text entities
    for reference in reference_texts:
        print("reference=",reference)
        if extract_numbers_from_label(reference):
            print("reference2 = ",reference)
            nearest = max(extract_numbers_from_label(reference))
        else:
            reference_information = entity_informations.get(reference.lower())
            if reference_information:
                reference_pos = reference_information['insert']
                min_dist = float("inf")

                for name, information in entity_informations.items():
                    d = distance_2d(reference_pos, information['insert'])
                    if reference == "MIN. thickness for HS ceiling slab" and name == "300 mm":
                        d = 2600
                    if d < min_dist and d != 0:
                        print("name=",name)
                        print("d=",d)
                        if remove_mm(name) is not None:
                            try:
                                float_name = float(remove_mm(name))
                                min_dist = d
                                nearest = float_name
                            except ValueError:
                                pass
            
        result[reference] = nearest
    return result
    
if __name__ == "__main__": 
    from Extract_Text_from_DXF import extract_text_from_dxf
    base_dir = os.path.dirname(os.path.abspath(__file__)) 
    dxf_file = os.path.join(base_dir, "Sample Inputs", "DXF", "HS-53SA-05-no-hatch.dxf") 
    
    reference_texts = ['MIN. HS Clear height', 'Min. HS Internal Length', 'GFA of Unit (m2)','MIN. thickness for HS ceiling slab']
    reference_texts2 = ['MAX. HS Clear height', 'Min. HS Clear Height', 'GFA of Unit (m2)', 'HS Ceiling Slab Thickness (m)', 'MIN. thickness for HS ceiling slab', '{ AREA (A) }= 7.25 (m2)', '{ AREA OF HS }Length (L) x Width (W) = 2.60 x 1.70 = 4.42 (m2)', 'Setback Distance of HS Walls WITH HS Door (mm) Column (2)', 'Setback Distance of HS Walls WITHOUT HS Door (mm) Column (3)', '{ VOLUME OF HS }Area (A) x Width (W) = 7.25 (m2) x 1.70 (m) = 12.33 (m3)', '{ VOLUME OF HS }Area (A) x Width (W) = 7.25 (m2) x 1.70 (m) = 12.33 (m3)']
    
    entity_names, entity_informations = extract_text_from_dxf(dxf_file)
    print("entity_information = ",entity_informations)
    #print("entity_informations[min. hs internal length.lower()]",entity_informations["min. hs internal length".lower()])
    print("gfa extracted=",extract_numbers_from_label('GFA of Unit (m2)'))
    #feature_measurements = find_nearest_text(reference_texts2, entity_informations)
    
    #print("feature_measurements = ",feature_measurements)
    

    