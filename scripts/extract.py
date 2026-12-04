
import pandas as pd
from sqlalchemy import text

from config.database import engine, SOURCE_SCHEMA


# Tables sources nécessaires au Data Warehouse
SOURCE_TABLES = [
    "Sales.SalesOrderHeader",
    "Sales.SalesOrderDetail",
    "Sales.Customer",
    "Person.Person",
    "Production.Product",
    "Production.ProductSubcategory",
    "Production.ProductCategory",
    "Production.ProductInventory",
    "Production.Location",
    "Purchasing.PurchaseOrderHeader",
    "Purchasing.PurchaseOrderDetail",
    "Purchasing.Vendor",
    "Sales.SalesTerritory",
]

def extract_table(table_name):
    """
    Extraire une table depuis AdventureWorks.
    """
    query = text(
        f'SELECT * FROM "{SOURCE_SCHEMA}"."{table_name}"'
    )

    df = pd.read_sql(query, engine)

    print(f"{table_name} : {len(df)} lignes extraites")

    return df


def extract_all():
    """
    Extraire toutes les tables nécessaires.
    """
    extracted_data = {}

    for table_name in SOURCE_TABLES:
        df = extract_table(table_name)

        key = table_name.split(".")[-1]
        extracted_data[key] = df

    print("\nExtraction terminée !")

    return extracted_data


if __name__ == "__main__":
    data = extract_all()

    print("\nRésumé de l'extraction :")

    for table_name, df in data.items():
        print(f"{table_name} : {df.shape}")
