import os
from Extract_Dimensions_From_DXF import extract_dimensions_from_dxf
from Extract_JsonLogic_Variables import extract_json_vars
from Extract_Features_To_Find_For_Dimension import extract_features_to_find_dimension
from Extract_Dimensions_from_dxf_diemnsions import extract_measurements
from Extract_Text_from_DXF import extract_text_from_dxf
from Extract_Features_To_Find_For_Text import extract_features_to_find_text
from Extract_Dimensions_from_dxf_text import find_nearest_text
from Check_Compliance import check_compliance

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    dxf_path = os.path.join(base_dir, 'Sample Inputs','DXF' ,'HS-53SA-05-no-hatch.dxf')
    json_path = os.path.join(base_dir, 'Sample Inputs','JSON' ,'HS JsonRules.json')

    json_variables = extract_json_vars(json_path)
    dxf_dimensions = extract_dimensions_from_dxf(dxf_path)

    print("json_variables",json_variables)
    print("dxf_dimensions",dxf_dimensions)

    features_map, dxf_features = extract_features_to_find_dimension(json_variables,dxf_dimensions)

    print("dxf_features =",dxf_features)
    print("features_map =",features_map)
    empty_features = []
    for feature, dimensions in features_map.items():
        if dimensions != []:
            print("feature",feature)
            print("dimensions",dimensions)
            extracted_measurments = extract_measurements(dxf_path, dimensions)
            features_map[feature] = extracted_measurments
            print(extracted_measurments)
            print(features_map)
        else:
            empty_features.append(feature)
    
    print("empty_features=",empty_features)

    text_content, all_text_content = extract_text_from_dxf(dxf_path)

    features_map2, dxf_texts2 = extract_features_to_find_text(empty_features,text_content)

    print("feature map2=",features_map2)

    for feature2, text in features_map2.items():
        if text != []:
            print("feature",feature2)
            print("dimensions",text)
            extracted_measurments2 = find_nearest_text(text, all_text_content)
            features_map2[feature2] = extracted_measurments2
            print(extracted_measurments2)
            print(features_map2)

    print("features_map2 =",features_map2)
    merged_feature_map = {**features_map, **features_map2}

    print("features_map =",merged_feature_map)

    check_compliance(json_path,merged_feature_map)
