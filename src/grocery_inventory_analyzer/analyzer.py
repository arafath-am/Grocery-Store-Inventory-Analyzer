import numpy as np
import pandas as pd


def inventory_summary(inventory: pd.DataFrame) -> pd.DataFrame:
    """Create a one-row summary of current inventory health."""
    df = inventory.copy()
    df["inventory_value"] = df["current_stock"] * df["unit_cost"]
    df["potential_revenue"] = df["current_stock"] * df["unit_price"]

    summary = {
        "total_products": df["product_id"].nunique(),
        "total_units_in_stock": int(df["current_stock"].sum()),
        "total_inventory_value": round(float(df["inventory_value"].sum()), 2),
        "total_potential_revenue": round(float(df["potential_revenue"].sum()), 2),
        "low_stock_product_count": int((df["current_stock"] < df["reorder_level"]).sum()),
        "average_stock_per_product": round(float(df["current_stock"].mean()), 2),
    }
    return pd.DataFrame([summary])


def low_stock_items(inventory: pd.DataFrame) -> pd.DataFrame:
    """Return products where stock is below reorder level."""
    df = inventory.copy()
    df["stock_gap"] = np.maximum(df["reorder_level"] - df["current_stock"], 0)
    result = df[df["stock_gap"] > 0].copy()
    return result.sort_values(["stock_gap", "category"], ascending=[False, True])[
        ["product_id", "product_name", "category", "current_stock", "reorder_level", "stock_gap"]
    ]


def expiry_risk(inventory: pd.DataFrame, today: str | pd.Timestamp | None = None) -> pd.DataFrame:
    """Flag products based on how close they are to expiry."""
    df = inventory.copy()
    current_day = pd.Timestamp(today).normalize() if today is not None else pd.Timestamp.today().normalize()
    df["days_to_expiry"] = (df["expiry_date"] - current_day).dt.days

    conditions = [
        df["days_to_expiry"] <= 7,
        df["days_to_expiry"].between(8, 30, inclusive="both"),
    ]
    labels = ["Critical", "Warning"]
    df["expiry_status"] = np.select(conditions, labels, default="Safe")

    result = df[df["expiry_status"].isin(["Critical", "Warning"])].copy()
    return result.sort_values("days_to_expiry")[
        ["product_id", "product_name", "category", "current_stock", "expiry_date", "days_to_expiry", "expiry_status"]
    ]


def category_performance(inventory: pd.DataFrame, sales: pd.DataFrame) -> pd.DataFrame:
    """Combine inventory and sales to create category level metrics."""
    inventory_value = inventory.assign(
        inventory_value=inventory["current_stock"] * inventory["unit_cost"]
    ).groupby("category", as_index=False).agg(
        product_count=("product_id", "nunique"),
        total_stock=("current_stock", "sum"),
        inventory_value=("inventory_value", "sum"),
    )

    sales_with_category = sales.merge(
        inventory[["product_id", "category", "product_name"]], on="product_id", how="left"
    )

    sales_summary = sales_with_category.groupby("category", as_index=False).agg(
        total_quantity_sold=("quantity_sold", "sum"),
        total_sales_revenue=("sales_amount", "sum"),
        active_sales_days=("sale_date", "nunique"),
    )

    result = inventory_value.merge(sales_summary, on="category", how="left").fillna(0)
    result["revenue_per_inventory_dollar"] = np.where(
        result["inventory_value"] > 0,
        result["total_sales_revenue"] / result["inventory_value"],
        0,
    )

    money_cols = ["inventory_value", "total_sales_revenue", "revenue_per_inventory_dollar"]
    for col in money_cols:
        result[col] = result[col].round(2)

    return result.sort_values("total_sales_revenue", ascending=False)


def product_sales_velocity(sales: pd.DataFrame, inventory: pd.DataFrame, window_days: int = 14) -> pd.DataFrame:
    """Calculate average daily quantity sold for each product."""
    if sales.empty:
        return pd.DataFrame(columns=["product_id", "product_name", "category", "avg_daily_sales"])

    max_date = sales["sale_date"].max()
    min_date = max_date - pd.Timedelta(days=window_days - 1)
    recent_sales = sales[sales["sale_date"].between(min_date, max_date)].copy()

    velocity = recent_sales.groupby("product_id", as_index=False).agg(
        recent_units_sold=("quantity_sold", "sum"),
        sales_days=("sale_date", "nunique"),
    )
    velocity["avg_daily_sales"] = velocity["recent_units_sold"] / window_days

    result = inventory[["product_id", "product_name", "category", "current_stock"]].merge(
        velocity, on="product_id", how="left"
    ).fillna({"recent_units_sold": 0, "sales_days": 0, "avg_daily_sales": 0})

    result["estimated_days_of_stock_left"] = np.where(
        result["avg_daily_sales"] > 0,
        result["current_stock"] / result["avg_daily_sales"],
        np.inf,
    )
    result["estimated_days_of_stock_left"] = result["estimated_days_of_stock_left"].replace(np.inf, 9999).round(1)
    result["avg_daily_sales"] = result["avg_daily_sales"].round(2)
    return result


def fast_moving_items(sales: pd.DataFrame, inventory: pd.DataFrame, top_n: int = 10) -> pd.DataFrame:
    velocity = product_sales_velocity(sales, inventory)
    return velocity.sort_values("avg_daily_sales", ascending=False).head(top_n)


def slow_moving_items(sales: pd.DataFrame, inventory: pd.DataFrame, bottom_n: int = 10) -> pd.DataFrame:
    velocity = product_sales_velocity(sales, inventory)
    active_stock = velocity[velocity["current_stock"] > 0].copy()
    return active_stock.sort_values(["avg_daily_sales", "current_stock"], ascending=[True, False]).head(bottom_n)
