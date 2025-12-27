import os
import json

# Ask user for input folder path
FOLDER_PATH = input("Enter the folder path containing JSON files: ").strip()

# Fields to compare
FIELDS_TO_COMPARE = [
    "uid",
    "pupil_distance",
    "gender",
    "age",
    "skin_tune",
    "monk_skin_tune"
]

# Extract only the relevant fields
def extract_fields(data):
    user_info = data.get("user_info", {})
    return {
        "uid": user_info.get("uid"),
        "pupil_distance": user_info.get("pupil_distance"),
        "gender": user_info.get("gender", {}).get("value"),
        "age": user_info.get("age"),
        "skin_tune": user_info.get("skin_tune", {}).get("value"),
        "monk_skin_tune": user_info.get("monk_skin_tune", {}).get("value"),
    }

# Load JSON files
all_data = {}
for filename in os.listdir(FOLDER_PATH):
    if filename.endswith(".json"):
        filepath = os.path.join(FOLDER_PATH, filename)
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                all_data[filename] = extract_fields(data)
        except Exception as e:
            print(f"Error reading {filename}: {e}")

# Compare and show only differing values
print("\nFiles with different field values:")

for field in FIELDS_TO_COMPARE:
    value_to_files = {}
    for file, values in all_data.items():
        val = values[field]
        value_to_files.setdefault(val, []).append(file)

    if len(value_to_files) > 1:
        # Identify the most common value
        most_common_value = max(value_to_files.items(), key=lambda x: len(x[1]))[0]
        
        # Find and show the files with other (differing) values
        print(f"\n🔸 {field} differences (compared to most common '{most_common_value}'):")
        for val, files in value_to_files.items():
            if val != most_common_value:
                for f in files:
                    print(f"  - File: {f} ➤ Value: {val}")
