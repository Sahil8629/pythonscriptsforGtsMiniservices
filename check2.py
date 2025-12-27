import os
import json
from collections import defaultdict

# Ask user for the folder containing JSON files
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

# Extract and format value + label pairs as "value (label)"
def extract_fields(data):
    user_info = data.get("user_info", {})

    def get_combined(field_name):
        value = user_info.get(field_name, {}).get("value", "N/A")
        label = user_info.get(field_name, {}).get("label", "N/A")
        return f"{value} ({label})"

    return {
        "uid": str(user_info.get("uid", "N/A")),
        "pupil_distance": str(user_info.get("pupil_distance", "N/A")),
        "gender": get_combined("gender"),
        "age": str(user_info.get("age", "N/A")),
        "skin_tune": get_combined("skin_tune"),
        "monk_skin_tune": get_combined("monk_skin_tune"),
    }

# Load and extract from all JSON files
all_data = {}
for filename in os.listdir(FOLDER_PATH):
    if filename.endswith(".json"):
        filepath = os.path.join(FOLDER_PATH, filename)
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                all_data[filename] = extract_fields(data)
        except Exception as e:
            print(f"❌ Error reading {filename}: {e}")

# Compare fields
print("\nFiles with different field values:")
for field in FIELDS_TO_COMPARE:
    value_to_files = defaultdict(list)
    for file, fields in all_data.items():
        val = fields.get(field, "N/A")
        value_to_files[val].append(file)

    if len(value_to_files) > 1:
        most_common_value = max(value_to_files.items(), key=lambda x: len(x[1]))[0]
        print(f"\n🔸 {field} differences (most common: '{most_common_value}'):")
        for val, files in value_to_files.items():
            if val != most_common_value:
                for f in files:
                    print(f"  - File: {f} ➤ Value: {val}")
