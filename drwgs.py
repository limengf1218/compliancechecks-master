import os
import tempfile
import pandas as pd
import streamlit as st
import ast

# --- pipeline functions ---
from DXF_Compliance_Check.Extract_Dimensions_From_DXF import extract_dimensions_from_dxf
from DXF_Compliance_Check.Extract_JsonLogic_Variables import extract_json_vars
from DXF_Compliance_Check.Extract_Features_To_Find_For_Dimension import extract_features_to_find_dimension
from DXF_Compliance_Check.Extract_Dimensions_from_dxf_diemnsions import extract_measurements
from DXF_Compliance_Check.Extract_Text_from_DXF import extract_text_from_dxf
from DXF_Compliance_Check.Extract_Features_To_Find_For_Text import extract_features_to_find_text
from DXF_Compliance_Check.Extract_Dimensions_from_dxf_text import find_nearest_text
from DXF_Compliance_Check.Check_Compliance import check_compliance


# ----------------------------
# Helper functions: render compliance results, rule to text
# ----------------------------

def rule_to_text(rule):
    """
    Convert a JSONLogic rule (dict) into a human-readable string.
    Supports <, >, <=, >=, ==, !=, and/or/if.
    """
    if isinstance(rule, dict):
        for op, args in rule.items():
            if op == "var":
                return str(args if isinstance(args, str) else args[0])

            elif op in ("<", ">", "<=", ">=", "==", "!="):
                left = rule_to_text(args[0])
                right = rule_to_text(args[1])
                return f"{left} {op} {right}"

            elif op == "and":
                return " AND ".join(rule_to_text(a) for a in args)
            elif op == "or":
                return " OR ".join(rule_to_text(a) for a in args)

            elif op == "if":
                condition = rule_to_text(args[0])
                true_clause = rule_to_text(args[1])
                false_clause = rule_to_text(args[2])
                return f"If ({condition}) then ({true_clause}) else ({false_clause})"

            else:
                return f"[Unsupported rule: {op}]"

    elif isinstance(rule, list):
        return ", ".join(rule_to_text(r) for r in rule)
    else:
        return str(rule)

def render_compliance_results(grouped_results):
    """
    Display compliance results in Streamlit with rule text above
    and results formatted in a table with headers.
    Adds a separator row between multiple pass sets.
    """
    for idx, (rule, evaluations) in enumerate(grouped_results.items(), start=1):
        with st.expander(f"📌 Rule {idx}", expanded=False):
            st.markdown("**Rule Definition:**")
            try:
                parsed_rule = ast.literal_eval(rule)  # safely convert string back to dict
                human_text = rule_to_text(parsed_rule)
            except Exception:
                human_text = rule  # fallback to raw string if parsing fails

            st.markdown(f"**Rule:** {human_text}")

            # Remove placeholder entries
            clean_evals = [e for e in evaluations if e.get("labels") or e.get("values")]
            valid_evals = [e for e in clean_evals if isinstance(e.get("result"), bool)]

            if not valid_evals:
                st.warning("❌ Skipped (no data)")
                continue

            # Deduplicate by labels+values
            seen = set()
            unique_evals = []
            for e in valid_evals:
                key = (str(e.get("labels")), str(e.get("values")))
                if key not in seen:
                    seen.add(key)
                    unique_evals.append(e)

            passes = [e for e in unique_evals if e["result"]]
            fails = [e for e in unique_evals if not e["result"]]

            # Decide what to show
            if passes:
                sets_to_show = passes
            else:
                sets_to_show = fails[:1]

            # Build table rows
            table_rows = []
            for set_idx, entry in enumerate(sets_to_show, start=1):
                labels = entry.get("labels", {})
                values = entry.get("values", {})
                status = "✅ PASS" if entry["result"] else "❌ FAIL"

                if isinstance(labels, dict):
                    for var, lbl in labels.items():
                        val = values.get(var, "No Value")
                        table_rows.append({
                            "json_variable": str(var),
                            "feature name": str(lbl),
                            "measurement": str(val),
                            "result": str(status)
                        })
                else:
                    var = list(values.keys())[0] if values else "N/A"
                    val = list(values.values())[0] if values else "No Value"
                    table_rows.append({
                        "json_variable": str(var),
                        "feature name": str(labels),
                        "measurement": str(val),
                        "result": str(status)
                    })

                # Add a separator row if multiple sets exist
                if set_idx < len(sets_to_show):
                    table_rows.append({
                        "json_variable": "—",
                        "feature name": "—",
                        "measurement": "—",
                        "result": "—"
                    })

            # Convert all to string type for safe rendering
            df = pd.DataFrame(table_rows, columns=["json_variable", "feature name", "measurement", "result"])
            df = df.astype(str)
            st.table(df)


# ----------------------------
# Streamlit App
# ----------------------------
st.set_page_config(page_title="AEC Open Agents", page_icon="⚒️", layout="wide")

st.markdown(
    """
    <style>
    /* Make the page container a bit wider (instead of full width) */
    .block-container {
        max-width: 1000px;
        padding-left: 50px;
        padding-right: 50px;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# Header
st.markdown("<h1 style='text-align: center;'>DXF Drawings Parsing</h1>", unsafe_allow_html=True)

# Sidebar (select compliance set)
option = st.selectbox(
    "Choose Compliance Set",
    ["HS Under Staircase Requirement Set"]
)

# Map selector to JSON rules
base_dir = os.path.dirname(os.path.abspath(__file__))
rules_map = {
    "HS Under Staircase Requirement Set": os.path.join(base_dir, "DXF_Compliance_Check" ,"Sample Inputs", "JSON", "HS JsonRules.json")
}
json_path = rules_map[option]

# File Upload (only DXF)
dxf_file = st.file_uploader("Upload DXF File", type=["dxf"])

# Processing
if dxf_file:
    if st.button("Start Processing"):
        progress = st.progress(0)
        status = st.empty()

        with tempfile.NamedTemporaryFile(delete=False, suffix=".dxf") as tmp_dxf:
            tmp_dxf.write(dxf_file.read())
            dxf_path = tmp_dxf.name

        # Step 1: Extract JSON Variables
        status.text("Extracting JSON variables...")
        json_variables = extract_json_vars(json_path)
        progress.progress(10)
        with st.expander("🔎 JSON Variables"):
            st.json(json_variables)

        # Step 2: Extract DXF Dimensions
        status.text("Extracting DXF dimensions...")
        dxf_dimensions = extract_dimensions_from_dxf(dxf_path)
        progress.progress(25)
        with st.expander("📐 DXF Dimensions"):
            st.write(dxf_dimensions)

        # Step 3: Match Features (Dimensions)
        status.text("Matching features from dimensions...")
        features_map, dxf_features = extract_features_to_find_dimension(json_variables, dxf_dimensions)
        progress.progress(40)
        with st.expander("📌 Features from Dimensions"):
            st.write(features_map)

        # Step 4: Extract Measurements
        status.text("Extracting measurements...")
        empty_features = []
        for feature, dimensions in features_map.items():
            if dimensions:
                extracted = extract_measurements(dxf_path, dimensions)
                features_map[feature] = extracted
            else:
                empty_features.append(feature)
        progress.progress(55)

        # Step 5: Extract Text
        status.text("Extracting text content...")
        text_content, all_text_content = extract_text_from_dxf(dxf_path)
        progress.progress(70)
        with st.expander("📝 DXF Texts"):
            st.write(all_text_content)

        # Step 6: Match Features (Texts)
        status.text("Matching features from text...")
        features_map2, dxf_texts2 = extract_features_to_find_text(empty_features, text_content)
        for feature2, text in features_map2.items():
            if text:
                extracted2 = find_nearest_text(text, all_text_content)
                features_map2[feature2] = extracted2
        progress.progress(85)
        with st.expander("📌 Features from Text"):
            st.write(features_map2)

        # Step 7: Merge Features
        merged_feature_map = {**features_map, **features_map2}
        with st.expander("🗂️ Final Feature Map"):
            st.write(merged_feature_map)

        # Step 8: Run Compliance Check
        status.text("Checking compliance...")
        progress.progress(95)

        
        grouped_results = check_compliance(json_path, merged_feature_map)
        progress.progress(100)
        status.text("✅ Processing Completed!")

        # Display Results
        st.subheader("Compliance Results")
        render_compliance_results(grouped_results)
