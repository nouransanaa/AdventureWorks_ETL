
from sqlalchemy import text

from config.database import engine, DW_SCHEMA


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


FOREIGN_KEYS = {
    "fact_ventes": [
        ("product_id", "dim_produit", "product_id"),
        ("customer_id", "dim_client", "customer_id"),
        ("territory_id", "dim_territoire", "territory_id"),
        ("date_key", "dim_date", "date_key")
    ],
    "fact_achats": [
        ("product_id", "dim_produit", "product_id"),
        ("supplier_id", "dim_fournisseur", "business_entity_id"),
        ("order_date_key", "dim_date", "date_key"),
        ("ship_date_key", "dim_date", "date_key")
    ],
    "fact_stock": [
        ("product_id", "dim_produit", "product_id"),
        ("location_id", "dim_emplacement", "location_id")
    ]
}


def validate_row_count(connection, table, expected_data=None):

    query = text(
        f'SELECT COUNT(*) FROM "{DW_SCHEMA}"."{table}"'
    )

    actual = connection.execute(query).scalar()

    print(f"{table} : {actual} lignes")

    if expected_data is not None:
        expected = len(expected_data[table])

        if actual != expected:
            raise ValueError(
                f"{table} : attendu {expected}, obtenu {actual}"
            )

    return actual


def validate_primary_key(connection, table, keys):

    key_condition = " OR ".join(
        f'"{key}" IS NULL' for key in keys
    )

    null_query = text(f"""
        SELECT COUNT(*)
        FROM "{DW_SCHEMA}"."{table}"
        WHERE {key_condition}
    """)

    null_count = connection.execute(null_query).scalar()

    group_columns = ", ".join(
        f'"{key}"' for key in keys
    )

    duplicate_query = text(f"""
        SELECT COUNT(*)
        FROM (
            SELECT {group_columns}
            FROM "{DW_SCHEMA}"."{table}"
            GROUP BY {group_columns}
            HAVING COUNT(*) > 1
        ) duplicates
    """)

    duplicate_count = connection.execute(
        duplicate_query
    ).scalar()

    if null_count > 0 or duplicate_count > 0:
        raise ValueError(
            f"Clé primaire invalide dans {table} : "
            f"{null_count} NULL, {duplicate_count} doublons"
        )

    print(f"Clé primaire {table} : OK")


def validate_foreign_keys(connection):

    for fact_table, relationships in FOREIGN_KEYS.items():

        for fk_column, dim_table, dim_column in relationships:

            query = text(f"""
                SELECT COUNT(*)
                FROM "{DW_SCHEMA}"."{fact_table}" f
                LEFT JOIN "{DW_SCHEMA}"."{dim_table}" d
                    ON f."{fk_column}" = d."{dim_column}"
                WHERE f."{fk_column}" IS NULL
                   OR d."{dim_column}" IS NULL
            """)

            invalid_count = connection.execute(query).scalar()

            if invalid_count > 0:
                raise ValueError(
                    f"Relation invalide : {fact_table}.{fk_column} "
                    f"-> {dim_table}.{dim_column} "
                    f"({invalid_count} références invalides)"
                )

            print(
                f"{fact_table}.{fk_column} -> "
                f"{dim_table}.{dim_column} : OK"
            )


def validate_all(expected_data=None):

    print("\n========== VALIDATION DU DW ==========\n")

    with engine.connect() as connection:

        print("1. Vérification des volumes")

        for table in PRIMARY_KEYS:
            validate_row_count(
                connection,
                table,
                expected_data
            )

        print("\n2. Vérification des clés primaires")

        for table, keys in PRIMARY_KEYS.items():
            validate_primary_key(
                connection,
                table,
                keys
            )

        print("\n3. Vérification des relations")

        validate_foreign_keys(connection)

    print("\nToutes les validations sont réussies !")


if __name__ == "__main__":
    validate_all()
