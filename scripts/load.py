
import pandas as pd

from sqlalchemy import text

from config.database import engine, DW_SCHEMA


# Clés primaires réelles des tables du Data Warehouse
PRIMARY_KEYS = {
    "dim_date": ["date_key"],
    "dim_produit": ["product_id"],
    "dim_client": ["customer_id"],
    "dim_fournisseur": ["business_entity_id"],
    "dim_territoire": ["territory_id"],
    "dim_emplacement": ["location_id"],
    "fact_ventes": ["sales_order_detail_id"],
    "fact_achats": ["purchase_order_detail_id"],
    "fact_stock": ["product_id", "location_id"]
}


# Ordre de chargement : dimensions puis faits
LOAD_ORDER = [
    "dim_date",
    "dim_produit",
    "dim_client",
    "dim_fournisseur",
    "dim_territoire",
    "dim_emplacement",
    "fact_ventes",
    "fact_achats",
    "fact_stock"
]


def clean_value(value):
    """Convertit les valeurs Pandas en valeurs compatibles PostgreSQL."""

    if pd.isna(value):
        return None

    if isinstance(value, pd.Timestamp):
        return value.to_pydatetime()

    if hasattr(value, "item"):
        return value.item()

    return value


def load_table(connection, table_name, df, batch_size=1000):

    if table_name not in PRIMARY_KEYS:
        raise ValueError(f"Table non autorisée : {table_name}")

    if df.empty:
        print(f"{table_name} : aucune donnée à charger.")
        return

    primary_keys = PRIMARY_KEYS[table_name]

    columns = df.columns.tolist()

    # Vérifier que les clés primaires sont présentes
    for key in primary_keys:
        if key not in columns:
            raise ValueError(
                f"Clé primaire {key} absente de {table_name}"
            )

    # Colonnes à mettre à jour en cas de conflit
    update_columns = [
        col for col in columns
        if col not in primary_keys
    ]

    columns_sql = ", ".join(f'"{col}"' for col in columns)

    values_sql = ", ".join(
        f":{col}" for col in columns
    )

    conflict_sql = ", ".join(
        f'"{key}"' for key in primary_keys
    )

    if update_columns:
        update_sql = ", ".join(
            f'"{col}" = EXCLUDED."{col}"'
            for col in update_columns
        )

        action_sql = f"DO UPDATE SET {update_sql}"
    else:
        action_sql = "DO NOTHING"

    query = text(f"""
        INSERT INTO "{DW_SCHEMA}"."{table_name}"
        ({columns_sql})
        VALUES ({values_sql})
        ON CONFLICT ({conflict_sql})
        {action_sql}
    """)

    # Préparer les données
    records = [
        {
            column: clean_value(value)
            for column, value in record.items()
        }
        for record in df.to_dict(orient="records")
    ]

    # Chargement par lots
    for start in range(0, len(records), batch_size):

        batch = records[start:start + batch_size]

        connection.execute(query, batch)

    print(
        f"{table_name} : {len(df)} lignes traitées."
    )


def load_all(transformed_data):

    print("\n========== CHARGEMENT DW ==========\n")

    # Vérifier la présence des neuf tables
    missing_tables = [
        table for table in LOAD_ORDER
        if table not in transformed_data
    ]

    if missing_tables:
        raise ValueError(
            f"Tables manquantes : {missing_tables}"
        )

    # Une seule transaction pour tout le chargement
    with engine.begin() as connection:

        for table_name in LOAD_ORDER:

            df = transformed_data[table_name]

            load_table(
                connection,
                table_name,
                df
            )

    print("\nChargement terminé avec succès !")


if __name__ == "__main__":
    print(
        "Ce module doit être appelé depuis le pipeline."
    )
