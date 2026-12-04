
from scripts.extract import extract_all
from scripts.transform import transform_all

# 1. Extraction
source_data = extract_all()

# 2. Transformation
transformed_data = transform_all(source_data)

# 3. Vérification des résultats
print("\n========== TEST DES TRANSFORMATIONS ==========")

for name, df in transformed_data.items():
    print(f"\n{name}")
    print("Nombre de lignes :", len(df))
    print("Colonnes :", df.columns.tolist())
    print("Valeurs manquantes :", df.isnull().sum().sum())
    print(df.head(3))
