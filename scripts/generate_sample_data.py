from pathlib import Path
import random
from datetime import date, timedelta
import pandas as pd
import numpy as np

random.seed(42)
np.random.seed(42)

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
DATA_DIR.mkdir(exist_ok=True)

CATEGORIES = {
    "Dairy": ["Milk", "Cheddar Cheese", "Greek Yogurt", "Butter", "Cream Cheese"],
    "Produce": ["Banana", "Tomato", "Potato", "Spinach", "Apple"],
    "Bakery": ["Wheat Bread", "Bagel", "Croissant", "Muffin", "Tortilla"],
    "Frozen": ["Frozen Pizza", "Ice Cream", "Frozen Peas", "Frozen Fries", "Frozen Berries"],
    "Beverages": ["Orange Juice", "Soda Pack", "Sparkling Water", "Iced Tea", "Energy Drink"],
    "Snacks": ["Potato Chips", "Chocolate Bar", "Trail Mix", "Popcorn", "Crackers"],
}

SUPPLIERS = [
    {"supplier_id": "S001", "supplier_name": "FreshRoute Foods", "lead_time_days": 2},
    {"supplier_id": "S002", "supplier_name": "Daily Dairy Co", "lead_time_days": 3},
    {"supplier_id": "S003", "supplier_name": "Bakery Brothers", "lead_time_days": 1},
    {"supplier_id": "S004", "supplier_name": "ColdBox Wholesale", "lead_time_days": 5},
    {"supplier_id": "S005", "supplier_name": "City Beverage Supply", "lead_time_days": 4},
]


def generate_inventory() -> pd.DataFrame:
    rows = []
    product_num = 1
    today = date.today()

    for category, products in CATEGORIES.items():
        for product_name in products:
            supplier = random.choice(SUPPLIERS)
            unit_cost = round(random.uniform(0.5, 8.0), 2)
            markup = random.uniform(1.25, 1.9)
            unit_price = round(unit_cost * markup, 2)
            current_stock = random.randint(5, 180)
            reorder_level = random.randint(20, 75)

            if category in ["Dairy", "Produce", "Bakery"]:
                expiry_date = today + timedelta(days=random.randint(3, 35))
            else:
                expiry_date = today + timedelta(days=random.randint(45, 220))

            rows.append({
                "product_id": f"P{product_num:03d}",
                "product_name": product_name,
                "category": category,
                "current_stock": current_stock,
                "reorder_level": reorder_level,
                "unit_cost": unit_cost,
                "unit_price": unit_price,
                "expiry_date": expiry_date.isoformat(),
                "supplier_id": supplier["supplier_id"],
            })
            product_num += 1

    return pd.DataFrame(rows)


def generate_sales(inventory: pd.DataFrame, days: int = 60) -> pd.DataFrame:
    rows = []
    today = date.today()
    category_base_demand = {
        "Dairy": 9,
        "Produce": 12,
        "Bakery": 7,
        "Frozen": 4,
        "Beverages": 8,
        "Snacks": 10,
    }

    for _, product in inventory.iterrows():
        base = category_base_demand.get(product["category"], 5)
        product_multiplier = random.uniform(0.55, 1.55)

        for day_offset in range(days):
            sale_date = today - timedelta(days=days - day_offset)
            weekend_boost = 1.25 if sale_date.weekday() in [5, 6] else 1.0
            expected_sales = base * product_multiplier * weekend_boost
            quantity_sold = np.random.poisson(expected_sales)

            if quantity_sold > 0:
                rows.append({
                    "sale_date": sale_date.isoformat(),
                    "product_id": product["product_id"],
                    "quantity_sold": int(quantity_sold),
                    "unit_price": product["unit_price"],
                })

    return pd.DataFrame(rows)


def main() -> None:
    inventory = generate_inventory()
    sales = generate_sales(inventory)
    suppliers = pd.DataFrame(SUPPLIERS)

    inventory.to_csv(DATA_DIR / "sample_inventory.csv", index=False)
    sales.to_csv(DATA_DIR / "sample_sales.csv", index=False)
    suppliers.to_csv(DATA_DIR / "sample_suppliers.csv", index=False)

    print("Sample data generated in data/ folder.")


if __name__ == "__main__":
    main()
