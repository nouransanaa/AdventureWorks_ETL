
import pandas as pd
import numpy as np


def transform_all(data):
    """
    Transforme les données sources en 6 dimensions
    et 3 tables de faits.
    """

    print("\n========== TRANSFORMATION ==========\n")

    # ==========================================
    # 1. DIM_DATE
    # ==========================================

    dates = pd.date_range(
        start="2022-01-01",
        end="2026-12-31",
        freq="D"
    )

    dim_date = pd.DataFrame({
        "full_date": dates,
        "day_number": dates.day,
        "month_number": dates.month,
        "month_name": dates.month_name(),
        "quarter_number": dates.quarter,
        "year_number": dates.year,
        "day_name": dates.day_name(),
        "week_number": dates.isocalendar().week.astype(int)
    })

    dim_date["date_key"] = (
        dim_date["full_date"].dt.strftime("%Y%m%d").astype(int)
    )

    # ==========================================
    # 2. DIM_PRODUIT
    # ==========================================

    product = data["Product"].copy()
    subcategory = data["ProductSubcategory"].copy()
    category = data["ProductCategory"].copy()

    product = product.merge(
        subcategory[["ProductSubcategoryID", "ProductCategoryID", "Name"]]
        .rename(columns={"Name": "subcategory_name"}),
        on="ProductSubcategoryID",
        how="left"
    )

    product = product.merge(
        category[["ProductCategoryID", "Name"]]
        .rename(columns={"Name": "category_name"}),
        on="ProductCategoryID",
        how="left"
    )

    dim_produit = product[[
        "ProductID",
        "Name",
        "ProductNumber",
        "Color",
        "StandardCost",
        "ListPrice",
        "Size",
        "subcategory_name",
        "category_name"
    ]].copy()

    dim_produit.columns = [
        "product_id",
        "product_name",
        "product_number",
        "color",
        "standard_cost",
        "list_price",
        "size",
        "subcategory_name",
        "category_name"
    ]

    # ==========================================
    # 3. DIM_CLIENT
    # ==========================================

    client = data["Customer"].copy()
    person = data["Person"].copy()

    dim_client = client.merge(
        person[["BusinessEntityID", "FirstName", "LastName"]],
        left_on="PersonID",
        right_on="BusinessEntityID",
        how="left"
    )

    dim_client = dim_client[[
        "CustomerID",
        "PersonID",
        "StoreID",
        "TerritoryID",
        "FirstName",
        "LastName"
    ]].copy()

    dim_client.columns = [
        "customer_id",
        "person_id",
        "store_id",
        "territory_id",
        "first_name",
        "last_name"
    ]

    # ==========================================
    # 4. DIM_FOURNISSEUR
    # ==========================================

    dim_fournisseur = data["Vendor"][[
        "BusinessEntityID",
        "Name",
        "AccountNumber",
        "CreditRating",
        "PreferredVendorStatus",
        "ActiveFlag"
    ]].copy()

    dim_fournisseur.columns = [
        "business_entity_id",
        "supplier_name",
        "account_number",
        "credit_rating",
        "preferred_vendor_status",
        "active_flag"
    ]

    dim_fournisseur["preferred_vendor_status"] = (
        dim_fournisseur["preferred_vendor_status"].astype(bool)
    )

    dim_fournisseur["active_flag"] = (
        dim_fournisseur["active_flag"].astype(bool)
    )

    # ==========================================
    # 5. DIM_TERRITOIRE
    # ==========================================

    dim_territoire = data["SalesTerritory"][[
        "TerritoryID",
        "Name",
        "CountryRegionCode",
        "Group",
        "SalesYTD",
        "SalesLastYear",
        "CostYTD",
        "CostLastYear"
    ]].copy()

    dim_territoire.columns = [
        "territory_id",
        "territory_name",
        "country_region_code",
        "territory_group",
        "sales_ytd",
        "sales_last_year",
        "cost_ytd",
        "cost_last_year"
    ]

    # ==========================================
    # 6. DIM_EMPLACEMENT
    # ==========================================

    dim_emplacement = data["Location"][[
        "LocationID",
        "Name",
        "CostRate",
        "Availability"
    ]].copy()

    dim_emplacement.columns = [
        "location_id",
        "location_name",
        "cost_rate",
        "availability"
    ]

    # ==========================================
    # Préparation de la correspondance des dates
    # ==========================================

    date_lookup = dim_date[["full_date", "date_key"]].copy()

    # ==========================================
    # 7. FACT_VENTES
    # ==========================================

    sales = data["SalesOrderDetail"].merge(
        data["SalesOrderHeader"][[
            "SalesOrderID",
            "OrderDate",
            "CustomerID",
            "TerritoryID"
        ]],
        on="SalesOrderID",
        how="inner"
    )

    sales["OrderDate"] = pd.to_datetime(
        sales["OrderDate"]
    ).dt.normalize()

    sales = sales.merge(
        date_lookup,
        left_on="OrderDate",
        right_on="full_date",
        how="inner"
    )

    fact_ventes = sales[[
        "SalesOrderDetailID",
        "SalesOrderID",
        "date_key",
        "CustomerID",
        "TerritoryID",
        "ProductID",
        "OrderQty",
        "UnitPrice",
        "UnitPriceDiscount",
        "LineTotal"
    ]].copy()

    fact_ventes.columns = [
        "sales_order_detail_id",
        "sales_order_id",
        "date_key",
        "customer_id",
        "territory_id",
        "product_id",
        "order_qty",
        "unit_price",
        "unit_price_discount",
        "line_total"
    ]

    # ==========================================
    # 8. FACT_ACHATS
    # ==========================================

    purchases = data["PurchaseOrderDetail"].merge(
        data["PurchaseOrderHeader"][[
            "PurchaseOrderID",
            "OrderDate",
            "ShipDate",
            "VendorID"
        ]],
        on="PurchaseOrderID",
        how="inner"
    )

    purchases["OrderDate"] = pd.to_datetime(
        purchases["OrderDate"]
    ).dt.normalize()

    purchases["ShipDate"] = pd.to_datetime(
        purchases["ShipDate"]
    ).dt.normalize()

    purchases = purchases.merge(
        date_lookup.rename(columns={
            "full_date": "OrderDate",
            "date_key": "order_date_key"
        }),
        on="OrderDate",
        how="inner"
    )

    purchases = purchases.merge(
        date_lookup.rename(columns={
            "full_date": "ShipDate",
            "date_key": "ship_date_key"
        }),
        on="ShipDate",
        how="left"
    )

    purchases["shipping_delay_days"] = (
        purchases["ShipDate"] - purchases["OrderDate"]
    ).dt.days

    fact_achats = purchases[[
        "PurchaseOrderDetailID",
        "PurchaseOrderID",
        "order_date_key",
        "ship_date_key",
        "VendorID",
        "ProductID",
        "OrderQty",
        "UnitPrice",
        "LineTotal",
        "shipping_delay_days"
    ]].copy()

    fact_achats.columns = [
        "purchase_order_detail_id",
        "purchase_order_id",
        "order_date_key",
        "ship_date_key",
        "supplier_id",
        "product_id",
        "order_qty",
        "unit_price",
        "line_total",
        "shipping_delay_days"
    ]

    # ==========================================
    # 9. FACT_STOCK
    # ==========================================

    stock = data["ProductInventory"].merge(
        data["Product"][[
            "ProductID",
            "SafetyStockLevel",
            "ReorderPoint"
        ]],
        on="ProductID",
        how="inner"
    )

    stock = stock.merge(
        data["Location"][[
            "LocationID",
            "CostRate",
            "Availability"
        ]],
        on="LocationID",
        how="inner"
    )

    fact_stock = stock[[
        "ProductID",
        "LocationID",
        "Quantity",
        "SafetyStockLevel",
        "ReorderPoint",
        "CostRate",
        "Availability"
    ]].copy()

    fact_stock.columns = [
        "product_id",
        "location_id",
        "quantity",
        "safety_stock_level",
        "reorder_point",
        "cost_rate",
        "availability"
    ]

    fact_stock["stock_status"] = np.select(
        [
            fact_stock["quantity"] == 0,
            fact_stock["quantity"] < fact_stock["reorder_point"]
        ],
        [
            "Rupture de stock",
            "Stock faible"
        ],
        default="Stock suffisant"
    )

    # ==========================================
    # Résultat final
    # ==========================================

    transformed_data = {
        "dim_date": dim_date,
        "dim_produit": dim_produit,
        "dim_client": dim_client,
        "dim_fournisseur": dim_fournisseur,
        "dim_territoire": dim_territoire,
        "dim_emplacement": dim_emplacement,
        "fact_ventes": fact_ventes,
        "fact_achats": fact_achats,
        "fact_stock": fact_stock
    }

    print("Transformation terminée !\n")

    for table_name, df in transformed_data.items():
        print(f"{table_name} : {df.shape}")

    return transformed_data


if __name__ == "__main__":
    print(
        "Ce module doit être appelé depuis le pipeline "
        "après l'extraction."
    )
