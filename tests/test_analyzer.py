import pandas as pd

from grocery_inventory_analyzer.analyzer import low_stock_items, expiry_risk, inventory_summary
from grocery_inventory_analyzer.recommender import reorder_recommendations


def test_low_stock_items_detects_products_below_reorder_level():
    inventory = pd.DataFrame([
        {
            "product_id": "P001",
            "product_name": "Milk",
            "category": "Dairy",
            "current_stock": 8,
            "reorder_level": 20,
            "unit_cost": 2.0,
            "unit_price": 3.5,
            "expiry_date": pd.Timestamp("2026-06-20"),
            "supplier_id": "S001",
        },
        {
            "product_id": "P002",
            "product_name": "Rice",
            "category": "Pantry",
            "current_stock": 100,
            "reorder_level": 30,
            "unit_cost": 5.0,
            "unit_price": 8.0,
            "expiry_date": pd.Timestamp("2027-06-20"),
            "supplier_id": "S002",
        },
    ])

    result = low_stock_items(inventory)

    assert len(result) == 1
    assert result.iloc[0]["product_id"] == "P001"
    assert result.iloc[0]["stock_gap"] == 12


def test_expiry_risk_marks_critical_and_warning_items():
    inventory = pd.DataFrame([
        {
            "product_id": "P001",
            "product_name": "Yogurt",
            "category": "Dairy",
            "current_stock": 20,
            "reorder_level": 10,
            "unit_cost": 1.0,
            "unit_price": 2.0,
            "expiry_date": pd.Timestamp("2026-06-16"),
            "supplier_id": "S001",
        },
        {
            "product_id": "P002",
            "product_name": "Frozen Pizza",
            "category": "Frozen",
            "current_stock": 40,
            "reorder_level": 10,
            "unit_cost": 3.0,
            "unit_price": 6.0,
            "expiry_date": pd.Timestamp("2026-07-05"),
            "supplier_id": "S002",
        },
    ])

    result = expiry_risk(inventory, today="2026-06-11")

    statuses = dict(zip(result["product_id"], result["expiry_status"]))
    assert statuses["P001"] == "Critical"
    assert statuses["P002"] == "Warning"


def test_inventory_summary_calculates_total_value():
    inventory = pd.DataFrame([
        {
            "product_id": "P001",
            "product_name": "Milk",
            "category": "Dairy",
            "current_stock": 10,
            "reorder_level": 20,
            "unit_cost": 2.0,
            "unit_price": 4.0,
            "expiry_date": pd.Timestamp("2026-06-20"),
            "supplier_id": "S001",
        },
        {
            "product_id": "P002",
            "product_name": "Bread",
            "category": "Bakery",
            "current_stock": 5,
            "reorder_level": 10,
            "unit_cost": 1.5,
            "unit_price": 3.0,
            "expiry_date": pd.Timestamp("2026-06-15"),
            "supplier_id": "S002",
        },
    ])

    result = inventory_summary(inventory)

    assert result.iloc[0]["total_products"] == 2
    assert result.iloc[0]["total_units_in_stock"] == 15
    assert result.iloc[0]["total_inventory_value"] == 27.5


def test_reorder_recommendations_returns_needed_orders():
    inventory = pd.DataFrame([
        {
            "product_id": "P001",
            "product_name": "Banana",
            "category": "Produce",
            "current_stock": 5,
            "reorder_level": 20,
            "unit_cost": 0.4,
            "unit_price": 0.8,
            "expiry_date": pd.Timestamp("2026-06-20"),
            "supplier_id": "S001",
        }
    ])

    sales = pd.DataFrame([
        {"sale_date": pd.Timestamp("2026-06-01"), "product_id": "P001", "quantity_sold": 10, "unit_price": 0.8, "sales_amount": 8.0},
        {"sale_date": pd.Timestamp("2026-06-02"), "product_id": "P001", "quantity_sold": 12, "unit_price": 0.8, "sales_amount": 9.6},
        {"sale_date": pd.Timestamp("2026-06-03"), "product_id": "P001", "quantity_sold": 9, "unit_price": 0.8, "sales_amount": 7.2},
    ])

    suppliers = pd.DataFrame([
        {"supplier_id": "S001", "supplier_name": "FreshRoute Foods", "lead_time_days": 3}
    ])

    result = reorder_recommendations(
        inventory, sales, suppliers, safety_stock_days=5, velocity_window_days=3
    )

    assert not result.empty
    assert result.iloc[0]["recommended_order_qty"] > 0
