import os
import ezdxf
import re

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

def extract_dimensions_from_dxf(filepath):
    '''
    This code opens a dxf file using the ezdxf library, and extract all "TEXT" and "MTEXT" in the model space of the dxf
    It returns a list of extracted_text
    '''
    doc = ezdxf.readfile(filepath)
    msp = doc.modelspace()
    extracted_dimension = []

    # Extract TEXT entities, skip layer "0"
    for dimension_entity in msp.query("DIMENSION"):
        cleaned_text = clean_dxf_text(dimension_entity.dxf.text)
        if cleaned_text != '':
            extracted_dimension.append(cleaned_text)

    return extracted_dimension

# Example usage:
if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    dxf_file = os.path.join(base_dir, "Sample Inputs", "DXF", "HS-53SA-05-no-hatch.dxf")
    all_text_content = extract_dimensions_from_dxf(dxf_file)
    print("all text content =", all_text_content)
