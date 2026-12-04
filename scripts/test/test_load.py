
from scripts.extract import extract_all
from scripts.transform import transform_all
from scripts.load import load_all

# 1. Extraction
source_data = extract_all()

# 2. Transformation
transformed_data = transform_all(source_data)

# 3. Chargement dans PostgreSQL
load_all(transformed_data)

print("\nETL : extraction + transformation + chargement terminés.")
