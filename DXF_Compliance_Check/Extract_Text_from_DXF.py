import os
import ezdxf
import re

def clean_text(text):
    """
    Cleans AutoCAD MTEXT formatting codes (\H, \P, \l, \C, \c, \L, etc.)
    Returns plain human-readable text.
    """

    # 1. Remove blocks with height/color/formatting, keep their content
    text = re.sub(r"\{\\[^\}]*;([^}]*)\}", r"\1", text)

    # 2. Remove inline formatting codes (\C7, \c0, \L, \l, etc.)
    text = re.sub(r"\\[Cc]\d+;?", "", text)   # colors
    text = re.sub(r"\\[lL]", " ", text)       # line breaks/underline → space
    text = re.sub(r"\\P", " ", text)          # paragraph breaks → space

    # 3. Collapse multiple spaces
    text = re.sub(r"\s+", " ", text).strip()

    return text

def extract_text_from_dxf(filepath):
    '''
    This code opens a dxf file using the ezdxf library, and extract all "TEXT" and "MTEXT" in the model space of the dxf
    It returns a list of extracted_text
    '''
    doc = ezdxf.readfile(filepath)
    msp = doc.modelspace()
    extracted_texts = []
    entity_components = {}
    # Extract TEXT entities, skip layer "0"
    for text_entity in msp.query("TEXT"):
        cleaned_text = clean_text(text_entity.dxf.text)
        extracted_texts.append(cleaned_text)
        entity_components[cleaned_text.lower()]=text_entity.dxf.all_existing_dxf_attribs()


    # Extract MTEXT entities too (optional)
    for mtext_entity in msp.query("MTEXT"):
        cleaned_mtext = clean_text(mtext_entity.text)
        extracted_texts.append(cleaned_mtext)
        entity_components[cleaned_mtext.lower()]=mtext_entity.dxf.all_existing_dxf_attribs()

    return extracted_texts, entity_components

# Example usage:
if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    dxf_file = os.path.join(base_dir, "Sample Inputs", "DXF", "HS-53SA-05-no-hatch.dxf")
    text_content, all_text_content = extract_text_from_dxf(dxf_file)
    print("text_content", text_content)
    print("all text content =", all_text_content)
    print("574.34 = ", all_text_content["574.34"])
    print("gfa of unit (m2) =", all_text_content["gfa of unit (m2)"])
    print("nos. of hs =", all_text_content["nos. of hs"])
