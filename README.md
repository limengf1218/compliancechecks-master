# 🏗️ DXF Compliance Check

A lightweight Python pipeline to automatically verify design compliance by extracting and checking dimensions and text features from DXF drawings.

---

## 📌 Overview

This project provides a step-by-step process to:
- Parse DXF files
- Extract relevant dimensions and text labels
- Match extracted features to compliance rules
- Evaluate design compliance automatically

---

## 🚀 Pipeline

The program follows this workflow:

1. **Extract Variables from JSON**  
   Parse `json_var` from the given JSON file (defines compliance rules).

2. **Extract Dimensions from DXF**  
   Read geometric dimensions (lengths, heights, widths) from the DXF file.

3. **Extract Features to Find from DXF Dimensions**  
   Map the extracted dimensions to the compliance variables using llama3.1.

4. **Extract Dimensions from DXF Dimension Entities**  
   Get actual measured values (numerical dimensions) from DXF dimension entities.

5. **Extract Texts from DXF**  
   Read all text entities (TEXT, MTEXT) from the DXF file.

6. **Extract Features to Find from DXF Texts**  
   Match compliance variables to relevant DXF text labels using llama3.1.

7. **Extract Dimensions from DXF Texts**  
   Parse numeric values embedded in text entities (e.g., "HS Clear Height 2000mm").

8. **Check Compliance**  
   Evaluate extracted data against JSON logic rules to produce a compliance report.

---

## 🧰 Requirements

- Python 3.9+
- [ezdxf](https://pypi.org/project/ezdxf/)
- [ollama](https://pypi.org/project/ollama/)

Install dependencies:

```bash
pip install requirements.txt
